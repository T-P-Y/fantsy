from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.dungeons import ELEMENT_LABELS
from app.database.requests import get_user, get_shop_items, buy_item, sell_inventory_item

router = Router()

CLASS_LABELS = {
    "warrior": "⚔️ Воин",
    "ranger": "🏹 Стрелок",
    "mage": "🔮 Волшебник",
    "druid": "🌿 Друид",
    "all": "🌐 Все классы"
}


@router.callback_query(F.data == "menu:shop")
async def cb_shop_main(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    text = (
        f"⚖️ <b>ЛАВКА СТАРЬЁВЩИКА ГРЕГОРА</b>\n\n"
        f"<i>«Подходи, путник... У меня есть зелья, чтобы не сдохнуть в склепе, и сталь, снятая с тех, кому она не помогла».</i>\n\n"
        f"💰 Ваше золото: <b>{user.gold}</b>"
    )
    kb = InlineKeyboardBuilder()
    kb.button(text="🛒 Купить товары", callback_data="shop:buy_list")
    kb.button(text="💰 Продать вещи", callback_data="shop:sell_list")
    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "shop:buy_list")
async def cb_shop_buy_list(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    items = await get_shop_items()

    kb = InlineKeyboardBuilder()
    lines = [
        f"🛒 <b>ТОВАРЫ НА ПРИЛАВКЕ</b> (Золото: <b>{user.gold}</b>)\n",
        "Выберите товар, чтобы посмотреть характеристики и купить:\n"
    ]

    for item in items:
        mark = "🌐" if item.allowed_class == "all" else ("✅" if item.allowed_class == user.char_class else "🚫")
        lines.append(f"{mark} <b>{item.name}</b> — <b>{item.price} зол.</b>")
        kb.button(text=f"{mark} {item.name} ({item.price} з.)", callback_data=f"shop:inspect:{item.id}")

    kb.button(text="⬅️ Назад в лавку", callback_data="menu:shop")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("shop:inspect:"))
async def cb_shop_inspect(callback: CallbackQuery):
    _, _, item_id_str = callback.data.split(":")
    item_id = int(item_id_str)
    user = await get_user(callback.from_user.id)
    items = await get_shop_items()
    item = next((i for i in items if i.id == item_id), None)

    if not item:
        await callback.answer("Товар не найден.", show_alert=True)
        return

    class_req = CLASS_LABELS.get(item.allowed_class, item.allowed_class)
    bonuses = []
    if item.slot == "consumable":
        bonuses.append(f"❤️ Мгновенное лечение в бою: <b>+{item.bonus_hp} HP</b>")
    else:
        if item.bonus_hp: bonuses.append(f"❤️ Здоровье (HP): <b>+{item.bonus_hp}</b>")
        if item.bonus_atk: bonuses.append(f"⚔️ Мощь (ATK): <b>+{item.bonus_atk}</b>")
        if item.elem_type != "none" and item.elem_dmg > 0:
            el_name = ELEMENT_LABELS.get(item.elem_type, item.elem_type)
            bonuses.append(f"✨ Доп. урон ({el_name}): <b>+{item.elem_dmg}</b>")
        if item.bonus_armor: bonuses.append(f"🛡 Физ. защита (DEF): <b>+{item.bonus_armor}</b>")
        if item.bonus_mdef: bonuses.append(f"🔮 Маг. защита (M.DEF): <b>+{item.bonus_mdef}</b>")

    stats_str = "\n".join(bonuses) if bonuses else "<i>Без боевых бонусов</i>"
    warn = "\n⚠️ <i>Внимание: этот предмет не подходит вашему классу!</i>" if item.allowed_class not in ("all", user.char_class) else ""

    text = (
        f"🔍 <b>ТОВАР ЛАВКИ</b>\n\n"
        f"Название: <b>{item.name}</b>\n"
        f"Для класса: <b>{class_req}</b>{warn}\n\n"
        f"<b>Эффект:</b>\n{stats_str}\n\n"
        f"🏷 Цена: <b>{item.price} зол.</b> (У вас: <b>{user.gold} зол.</b>)"
    )

    kb = InlineKeyboardBuilder()
    kb.button(text=f"💳 Купить за {item.price} зол.", callback_data=f"shop:buy:{item.id}")
    kb.button(text="⬅️ К списку товаров", callback_data="shop:buy_list")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("shop:buy:"))
async def cb_shop_buy(callback: CallbackQuery):
    _, _, item_id_str = callback.data.split(":")
    ok, msg = await buy_item(callback.from_user.id, int(item_id_str))
    await callback.answer(msg, show_alert=not ok)
    await cb_shop_inspect(callback)


@router.callback_query(F.data == "shop:sell_list")
async def cb_shop_sell_list(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    sellable = [inv for inv in user.inventory if not inv.is_equipped]

    kb = InlineKeyboardBuilder()
    lines = [
        f"💰 <b>СКУПКА ВЕЩЕЙ</b> (Золото: <b>{user.gold}</b>)\n",
        "Нажмите на предмет, чтобы продать (надетые вещи скрыты):\n"
    ]

    if not sellable:
        lines.append("<i>В рюкзаке нет свободных вещей для продажи.</i>")
    else:
        for inv in sellable:
            sell_price = max(1, inv.item.price // 2)
            qty_str = f" x{inv.quantity}" if inv.quantity > 1 else ""
            lines.append(f"• <b>{inv.item.name}</b>{qty_str} — <b>+{sell_price} зол.</b>")
            kb.button(text=f"Продать: {inv.item.name} (+{sell_price} з.)", callback_data=f"shop:sell:{inv.id}")

    kb.button(text="⬅️ Назад в лавку", callback_data="menu:shop")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("shop:sell:"))
async def cb_shop_sell(callback: CallbackQuery):
    _, _, inv_id_str = callback.data.split(":")
    ok, msg = await sell_inventory_item(callback.from_user.id, int(inv_id_str))
    await callback.answer(msg, show_alert=not ok)
    await cb_shop_sell_list(callback)
