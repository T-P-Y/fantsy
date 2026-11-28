from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select

from app.game_data.quests import QUESTS_CATALOG
from app.database.models import async_session, UserQuest
from app.database.requests import get_user, accept_quest, claim_quest_reward

router = Router()


@router.callback_query(F.data == "menu:quests")
async def cb_quests_board(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    active_map = {q.quest_code: q.progress for q in user.quests}

    kb = InlineKeyboardBuilder()
    if active_map:
        kb.button(text=f"📋 Мои активные контракты ({len(active_map)})", callback_data="quests:active_only")

    lines = [
        "📜 <b>ДОСКА КОНТРАКТОВ ГИЛЬДИИ</b>\n",
        "Выберите заказ. Прогресс засчитывается автоматически в подземельях:\n"
    ]

    for q_code, q_info in QUESTS_CATALOG.items():
        req = q_info["required"]
        reward_str = f"💰 {q_info['reward_gold']} зол. + ✨ {q_info['reward_exp']} XP"
        if q_info.get("reward_item"):
            reward_str += " + 🧪 Зелье крови"

        if q_code in active_map:
            prog = active_map[q_code]
            if prog >= req:
                lines.append(f"✅ <b>{q_info['name']}</b> — <b>ВЫПОЛНЕНО ({prog}/{req})</b>\n<i>{q_info['desc']}</i>\nНаграда: {reward_str}\n")
                kb.button(text=f"🎁 Забрать: {q_info['name']}", callback_data=f"quest_claim:{q_code}")
            else:
                lines.append(f"⏳ <b>{q_info['name']}</b> — В процессе ({prog}/{req})\n<i>{q_info['desc']}</i>\nНаграда: {reward_str}\n")
        else:
            lines.append(f"📌 <b>{q_info['name']}</b> (0/{req})\n<i>{q_info['desc']}</i>\nНаграда: {reward_str}\n")
            kb.button(text=f"✍️ Взять: {q_info['name']}", callback_data=f"quest_take:{q_code}")

    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "quests:active_only")
async def cb_active_quests(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    kb = InlineKeyboardBuilder()
    lines = ["📋 <b>ВАШИ АКТИВНЫЕ КОНТРАКТЫ</b>\n"]

    if not user.quests:
        lines.append("<i>У вас сейчас нет активных заказов.</i>")
    else:
        for uq in user.quests:
            q_info = QUESTS_CATALOG.get(uq.quest_code)
            if not q_info:
                continue
            req = q_info["required"]
            done = uq.progress >= req
            status = "✅ <b>ГОТОВО К СДАЧЕ</b>" if done else f"⏳ Прогресс: <b>{uq.progress}/{req}</b>"
            lines.append(f"• <b>{q_info['name']}</b> — {status}\n<i>{q_info['desc']}</i>\n")
            if done:
                kb.button(text=f"🎁 Сдать: {q_info['name']}", callback_data=f"quest_claim:{uq.quest_code}")
            else:
                kb.button(text=f"❌ Отменить: {q_info['name']}", callback_data=f"quest_drop:{uq.quest_code}")

    kb.button(text="📜 Ко всем контрактам", callback_data="menu:quests")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("quest_drop:"))
async def cb_quest_drop(callback: CallbackQuery):
    _, q_code = callback.data.split(":")
    async with async_session() as session:
        uq = await session.scalar(
            select(UserQuest).where(UserQuest.user_id == callback.from_user.id, UserQuest.quest_code == q_code)
        )
        if uq:
            await session.delete(uq)
            await session.commit()
    await callback.answer("Контракт отменён.")
    await cb_active_quests(callback)


@router.callback_query(F.data.startswith("quest_take:"))
async def cb_quest_take(callback: CallbackQuery):
    _, q_code = callback.data.split(":")
    ok, msg = await accept_quest(callback.from_user.id, q_code)
    await callback.answer(msg, show_alert=not ok)
    await cb_quests_board(callback)


@router.callback_query(F.data.startswith("quest_claim:"))
async def cb_quest_claim(callback: CallbackQuery):
    _, q_code = callback.data.split(":")
    ok, msg = await claim_quest_reward(callback.from_user.id, q_code)
    await callback.answer(msg, show_alert=True)
    await cb_quests_board(callback)
