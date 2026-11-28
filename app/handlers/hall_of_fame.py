from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select, desc

from app.database.models import async_session, User
from app.game_data.classes import CLASSES_DATA
from app.database.requests import calculate_total_stats

router = Router()


def get_hof_kb(active_tab: str):
    kb = InlineKeyboardBuilder()
    kb.button(
        text="⭐ По уровню" if active_tab != "level" else "• ⭐ По уровню •",
        callback_data="hof:level"
    )
    kb.button(
        text="💰 По золоту" if active_tab != "gold" else "• 💰 По золоту •",
        callback_data="hof:gold"
    )
    kb.button(
        text="⚔️ По мощи" if active_tab != "power" else "• ⚔️ По мощи •",
        callback_data="hof:power"
    )
    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(3, 1)
    return kb.as_markup()


@router.callback_query(F.data == "menu:hof")
async def cb_hof_default(callback: CallbackQuery):
    await render_hof(callback, "level")


@router.callback_query(F.data.startswith("hof:"))
async def cb_hof_tab(callback: CallbackQuery):
    _, tab = callback.data.split(":")
    await render_hof(callback, tab)


async def render_hof(callback: CallbackQuery, tab: str):
    async with async_session() as session:
        result = await session.scalars(select(User))
        users = list(result.all())

    if tab == "gold":
        users.sort(key=lambda u: (u.gold, u.level), reverse=True)
        title = "💰 <b>ЗАЛ СЛАВЫ — БОГАТЕЙШИЕ ПУТНИКИ</b>"
    elif tab == "power":
        def calc_power(u: User) -> int:
            st = calculate_total_stats(u)
            el_sum = sum(st["elem_bonuses"].values())
            return st["atk"] * 3 + el_sum * 2 + st["armor"] * 2 + st["mdef"] * 2 + st["max_hp"] // 5
        users.sort(key=calc_power, reverse=True)
        title = "⚔️ <b>ЗАЛ СЛАВЫ — БОЕВАЯ МОЩЬ</b>"
    else:
        users.sort(key=lambda u: (u.level, u.exp), reverse=True)
        title = "⭐ <b>ЗАЛ СЛАВЫ — ВЕЛИЧАЙШИЕ ГЕРОИ</b>"

    medals = ["🥇", "🥈", "🥉"]
    lines = [f"{title}\n"]

    if not users:
        lines.append("<i>В летописи пока нет ни одного героя.</i>")
    else:
        for idx, u in enumerate(users[:10]):
            rank_icon = medals[idx] if idx < 3 else f"<b>{idx + 1}.</b>"
            name = f"@{u.username}" if u.username else f"Путник #{str(u.tg_id)[-4:]}"
            sub_name = CLASSES_DATA.get(u.char_class, {}).get("subclasses", {}).get(u.subclass, {}).get("name", u.subclass)

            if tab == "gold":
                metric = f"💰 <b>{u.gold} зол.</b> (Ур. {u.level})"
            elif tab == "power":
                st = calculate_total_stats(u)
                el_sum = sum(st["elem_bonuses"].values())
                pwr = st["atk"] * 3 + el_sum * 2 + st["armor"] * 2 + st["mdef"] * 2 + st["max_hp"] // 5
                metric = f"⚔️ Мощь: <b>{pwr}</b> (Ур. {u.level})"
            else:
                metric = f"⭐ <b>Ур. {u.level}</b> ({u.exp}/{u.level * 100} XP)"

            lines.append(f"{rank_icon} <b>{name}</b> — {sub_name}\n    {metric}")

        my_pos = next((i + 1 for i, u in enumerate(users) if u.tg_id == callback.from_user.id), None)
        if my_pos:
            lines.append(f"\n📍 Ваше место в рейтинге: <b>#{my_pos} из {len(users)}</b>")

    await callback.message.edit_text("\n".join(lines), reply_markup=get_hof_kb(tab), parse_mode="HTML")
    await callback.answer()
