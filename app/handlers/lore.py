from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.lore import WORLD_LORE, ELEMENTS_GUIDE, BESTIARY_ENTRIES
from app.handlers.ui import send_new_step

router = Router()


def get_lore_main_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text=WORLD_LORE["title"], callback_data="lore:world")
    kb.button(text=ELEMENTS_GUIDE["title"], callback_data="lore:elements")
    kb.button(text="👹 Бестиарий подземелий", callback_data="lore:bestiary")
    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)
    return kb.as_markup()


@router.callback_query(F.data == "menu:lore")
async def cb_lore_menu(callback: CallbackQuery):
    text = (
        "📖 <b>ЛЕТОПИСЬ ПЕПЕЛЬНЫХ ЗЕМЕЛЬ</b>\n\n"
        "<i>В углу таверны, у потрескивающей свечи, старый архивариус хранит свитки о падении старого мира, "
        "законах стихий и чудовищах, таящихся в глубинах.</i>\n\n"
        "Выберите главу для изучения:"
    )
    await send_new_step(callback, text, get_lore_main_kb(), image_name="lore_world.jpg")
    await callback.answer()


@router.callback_query(F.data == "lore:world")
async def cb_lore_world(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="📖 К оглавлению Летописи", callback_data="menu:lore")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)
    await send_new_step(callback, WORLD_LORE["text"], kb.as_markup(), image_name=WORLD_LORE["image"])
    await callback.answer()


@router.callback_query(F.data == "lore:elements")
async def cb_lore_elements(callback: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="📖 К оглавлению Летописи", callback_data="menu:lore")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)
    await send_new_step(callback, ELEMENTS_GUIDE["text"], kb.as_markup(), image_name=ELEMENTS_GUIDE["image"])
    await callback.answer()


@router.callback_query(F.data == "lore:bestiary")
async def cb_lore_bestiary(callback: CallbackQuery):
    text = (
        "👹 <b>БЕСТИАРИЙ ПОДЗЕМЕЛИЙ</b>\n\n"
        "Изучите повадки и стихийные слабости владык подземелий перед походом:"
    )
    kb = InlineKeyboardBuilder()
    for key, entry in BESTIARY_ENTRIES.items():
        kb.button(text=entry["title"], callback_data=f"lore:mob:{key}")
    kb.button(text="📖 К оглавлению Летописи", callback_data="menu:lore")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await send_new_step(callback, text, kb.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("lore:mob:"))
async def cb_lore_mob_detail(callback: CallbackQuery):
    _, _, key = callback.data.split(":")
    entry = BESTIARY_ENTRIES.get(key)
    if not entry:
        await callback.answer("Запись не найдена.", show_alert=True)
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="👹 Назад к Бестиарию", callback_data="lore:bestiary")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await send_new_step(callback, entry["text"], kb.as_markup(), image_name=entry["image"])
    await callback.answer()
