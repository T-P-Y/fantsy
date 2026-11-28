import os
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, FSInputFile
from aiogram.exceptions import TelegramBadRequest

ASSETS_DIR = "/app/assets"


def resolve_asset_path(image_name: str | None) -> str | None:
    if not image_name:
        return None
    full_path = os.path.join(ASSETS_DIR, image_name)
    if os.path.isfile(full_path):
        return full_path
    # Проверяем альтернативное расширение (.png если искали .jpg и наоборот)
    base, ext = os.path.splitext(full_path)
    alt_ext = ".png" if ext.lower() in (".jpg", ".jpeg") else ".jpg"
    if os.path.isfile(base + alt_ext):
        return base + alt_ext
    return None


async def send_new_step(
    callback: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    image_name: str | None = None
):
    """Убирает кнопки со старого сообщения и отправляет новое (с артом, если он есть в assets/)."""
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        pass

    img_path = resolve_asset_path(image_name)
    if img_path:
        await callback.message.answer_photo(
            photo=FSInputFile(img_path),
            caption=text,
            reply_markup=reply_markup,
            parse_mode="HTML"
        )
    else:
        await callback.message.answer(text, reply_markup=reply_markup, parse_mode="HTML")


async def send_message_with_optional_art(
    message: Message,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    image_name: str | None = None
):
    img_path = resolve_asset_path(image_name)
    if img_path:
        await message.answer_photo(
            photo=FSInputFile(img_path),
            caption=text,
            reply_markup=reply_markup,
            parse_mode="HTML"
        )
    else:
        await message.answer(text, reply_markup=reply_markup, parse_mode="HTML")
