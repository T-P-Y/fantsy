import logging
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.classes import CLASSES_DATA
from app.database.requests import get_user, create_character
from app.handlers.tavern import show_tavern

router = Router()


def get_classes_kb():
    kb = InlineKeyboardBuilder()
    for class_key, data in CLASSES_DATA.items():
        kb.button(text=data["name"], callback_data=f"pick_class:{class_key}")
    kb.adjust(2)
    return kb.as_markup()


@router.message(CommandStart())
async def cmd_start(message: Message):
    logging.info(f"User {message.from_user.id} (@{message.from_user.username}) sent /start")
    user = await get_user(message.from_user.id)
    if user:
        await show_tavern(message, user)
        return

    text = (
        "🌑 <b>ПЕПЕЛЬНЫЕ ЗЕМЛИ // ПРОБУЖДЕНИЕ</b>\n\n"
        "Мир погряз в скверне и вечных сумерках. Прежде чем ступить на проклятые тракты, "
        "выбери свой путь и призвание:"
    )
    await message.answer(text, reply_markup=get_classes_kb(), parse_mode="HTML")


@router.callback_query(F.data == "restart_char")
async def cb_restart_char(callback: CallbackQuery):
    text = (
        "🌑 <b>ПЕРЕРОЖДЕНИЕ</b>\n\n"
        "Выбери новый класс для своего героя:"
    )
    await callback.message.edit_text(text, reply_markup=get_classes_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("pick_class:"))
async def cb_pick_class(callback: CallbackQuery):
    _, class_key = callback.data.split(":")
    class_info = CLASSES_DATA[class_key]

    kb = InlineKeyboardBuilder()
    text_lines = [f"<b>{class_info['name']}</b>\n<i>{class_info['desc']}</i>\n\nВыбери специализацию:"]

    for sub_key, sub_data in class_info["subclasses"].items():
        text_lines.append(
            f"\n<b>{sub_data['name']}</b> — {sub_data['desc']}\n"
            f"❤️ HP: {sub_data['hp']} | ⚔️ АТК: {sub_data['atk']} | 🛡 БРН: {sub_data['armor']}"
        )
        kb.button(text=sub_data["name"], callback_data=f"pick_sub:{class_key}:{sub_key}")

    kb.button(text="⬅️ Назад к выбору класса", callback_data="restart_char")
    kb.adjust(2, 1)

    await callback.message.edit_text("\n".join(text_lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("pick_sub:"))
async def cb_pick_sub(callback: CallbackQuery):
    _, class_key, sub_key = callback.data.split(":")
    await create_character(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        char_class=class_key,
        subclass_key=sub_key
    )
    user = await get_user(callback.from_user.id)
    logging.info(f"User {user.tg_id} created character: {sub_key}")
    await callback.answer("Персонаж создан! Стартовая экипировка надета.")
    await show_tavern(callback.message, user, is_edit=True)
