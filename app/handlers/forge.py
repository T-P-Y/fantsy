from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.shop import FORGE_RECIPES, MAX_UPGRADE_LEVEL
from app.database.requests import (
    get_user,
    upgrade_inventory_item,
    get_item_effective_bonuses,
    format_inv_item_name,
)

router = Router()


@router.callback_query(F.data == "menu:forge")
async def cb_forge_list(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    gear = [i for i in user.inventory if i.item.slot not in ("consumable", "junk")]

    kb = InlineKeyboardBuilder()
    lines = [
        f"⚒️ <b>КУЗНИЦА ПЕПЕЛЬНОГО МОЛОТА</b> (Золото: <b>{user.gold}</b>)\n",
        "<i>«Тащи сюда сталь и трофеи с тварей. Закалю так, что даже драконья чешуя треснет».</i>\n",
        "Выберите снаряжение для заточки (макс. +5):"
    ]

    if not gear:
        lines.append("\n<i>У вас нет экипировки для улучшения.</i>")
    else:
        for inv in gear:
            lvl = inv.upgrade_level or 0
            eq_mark = "✅ " if inv.is_equipped else ""
            title = format_inv_item_name(inv)
            if lvl >= MAX_UPGRADE_LEVEL:
                lines.append(f"• {eq_mark}<b>{title}</b> [МАКС.]")
            else:
                rec = FORGE_RECIPES[lvl + 1]
                lines.append(f"• {eq_mark}<b>{title}</b> -> +{lvl + 1} ({rec['gold']} зол. + {rec['mat_name']} x{rec['mat_qty']})")
            kb.button(text=f"⚒️ {title}", callback_data=f"forge:inspect:{inv.id}")

    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("forge:inspect:"))
async def cb_forge_inspect(callback: CallbackQuery):
    _, _, inv_id_str = callback.data.split(":")
    inv_id = int(inv_id_str)
    user = await get_user(callback.from_user.id)
    inv = next((i for i in user.inventory if i.id == inv_id), None)

    if not inv:
        await callback.answer("Предмет не найден.", show_alert=True)
        await cb_forge_list(callback)
        return

    lvl = inv.upgrade_level or 0
    eff = get_item_effective_bonuses(inv)
    title = format_inv_item_name(inv)

    cur_stats = []
    if eff["hp"]: cur_stats.append(f"❤️ HP: +{eff['hp']}")
    if eff["atk"]: cur_stats.append(f"⚔️ ATK: +{eff['atk']}")
    if inv.item.elem_type != "none" and eff["elem_dmg"]:
        cur_stats.append(f"✨ Стихия: +{eff['elem_dmg']}")
    if eff["armor"]: cur_stats.append(f"🛡 DEF: +{eff['armor']}")
    if eff["mdef"]: cur_stats.append(f"🔮 M.DEF: +{eff['mdef']}")

    kb = InlineKeyboardBuilder()
    if lvl >= MAX_UPGRADE_LEVEL:
        text = (
            f"⚒️ <b>НАКОВАЛЬНЯ: {title}</b>\n\n"
            f"Текущие бонусы: {', '.join(cur_stats)}\n\n"
            f"🌟 <b>Достигнут максимальный уровень улучшения (+5)!</b>"
        )
    else:
        next_lvl = lvl + 1
        rec = FORGE_RECIPES[next_lvl]
        mat_have = sum(i.quantity for i in user.inventory if i.item.code == rec["mat_code"])

        if inv.item.slot == "weapon":
            gain_str = "+3 ATK" + (" и +2 к стихии" if inv.item.elem_type != "none" and inv.item.elem_dmg > 0 else "")
        elif inv.item.slot == "armor":
            gain_str = "+10 HP, +2 DEF, +2 M.DEF"
        else:
            gain_str = "+8 HP, +1 ATK, +1 DEF, +1 M.DEF"

        text = (
            f"⚒️ <b>НАКОВАЛЬНЯ: {title}</b>\n\n"
            f"Текущие бонусы: {', '.join(cur_stats)}\n"
            f"Прирост при заточке до <b>+{next_lvl}</b>: <b>{gain_str}</b>\n\n"
            f"<b>Требуется для ковки:</b>\n"
            f"💰 Золото: <b>{rec['gold']}</b> (у вас: {user.gold})\n"
            f"📦 Материал: <b>{rec['mat_name']} x{rec['mat_qty']}</b> (у вас: {mat_have})"
        )
        kb.button(text=f"🔥 Закалить до +{next_lvl}", callback_data=f"forge:do:{inv.id}")

    kb.button(text="⬅️ К выбору снаряжения", callback_data="menu:forge")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("forge:do:"))
async def cb_forge_do(callback: CallbackQuery):
    _, _, inv_id_str = callback.data.split(":")
    ok, msg = await upgrade_inventory_item(callback.from_user.id, int(inv_id_str))
    await callback.answer(msg, show_alert=True)
    await cb_forge_inspect(callback)
