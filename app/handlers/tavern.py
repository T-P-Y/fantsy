from app.game_data.quests import QUESTS_CATALOG
from app.handlers.ui import send_new_step, send_message_with_optional_art
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.classes import CLASSES_DATA
from app.game_data.dungeons import ELEMENT_LABELS
from app.database.requests import get_user, calculate_total_stats, toggle_equip_item, heal_user_full, allocate_stat_point, get_item_effective_bonuses, format_inv_item_name

router = Router()

CLASS_LABELS = {
    "warrior": "⚔️ Воин",
    "ranger": "🏹 Стрелок",
    "mage": "🔮 Волшебник",
    "druid": "🌿 Друид",
    "all": "🌐 Все классы"
}

SLOT_LABELS = {
    "weapon": "🗡 Оружие",
    "armor": "🛡 Броня",
    "accessory": "💍 Аксессуар",
    "consumable": "🧪 Расходник",
    "junk": "📦 Трофей (хлам)",
    "material": "🌿 Ресурс для крафта"
}



def format_active_quests_block(user) -> str:
    if not getattr(user, "quests", None):
        return ""
    rows = ["\n\n📋 <b>Активные контракты:</b>"]
    for uq in user.quests:
        q_info = QUESTS_CATALOG.get(uq.quest_code)
        if not q_info:
            continue
        req = q_info["required"]
        mark = "✅ ГОТОВО!" if uq.progress >= req else f"{uq.progress}/{req}"
        rows.append(f"• {q_info['name']}: <b>{mark}</b>")
    return "\n".join(rows)

def get_tavern_kb(stat_points: int = 0, quests_badge: str = ""):
    kb = InlineKeyboardBuilder()
    prof_label = f"👤 Профиль (⬆️+{stat_points})" if stat_points > 0 else "👤 Профиль"
    kb.button(text=prof_label, callback_data="menu:profile")
    kb.button(text="🎒 Инвентарь", callback_data="menu:inventory")
    kb.button(text="🕯 Подземелья", callback_data="menu:dungeons")
    kb.button(text="⚖️ Лавка", callback_data="menu:shop")
    kb.button(text=f"📜 Контракты{quests_badge}", callback_data="menu:quests")
    kb.button(text="⚒️ Кузница", callback_data="menu:forge")
    kb.button(text="🌲 Ремесло", callback_data="menu:gather")
    kb.button(text="📖 Летопись", callback_data="menu:lore")
    kb.button(text="🏆 Зал славы", callback_data="menu:hof")
    kb.button(text="🔥 Отдохнуть у очага (10 зол.)", callback_data="menu:rest")
    kb.adjust(2, 2, 2, 2, 2)
    return kb.as_markup()


async def show_tavern(message: Message, user, is_edit: bool = False):
    stats = calculate_total_stats(user)
    sub_name = CLASSES_DATA[user.char_class]["subclasses"][user.subclass]["name"]
    pts_notice = f"\n✨ <i>Доступно очков прокачки: <b>{user.stat_points}</b> (зайдите в Профиль)</i>" if user.stat_points > 0 else ""
    quests_block = format_active_quests_block(user)
    u_quests = getattr(user, "quests", [])
    ready_cnt = sum(1 for uq in u_quests if uq.progress >= QUESTS_CATALOG.get(uq.quest_code, {}).get("required", 999))
    q_badge = f" (🎁 {ready_cnt})" if ready_cnt > 0 else (f" ({len(u_quests)})" if u_quests else "")

    text = (
        f"🍺 <b>ТАВЕРНА «ПОСЛЕДНИЙ ПРИЮТ»</b>\n\n"
        f"В очаге потрескивают сырые поленья, отгоняя промозглый туман с улицы.\n"
        f"Путник: <b>{sub_name}</b> (Ур. {user.level})\n"
        f"❤️ Здоровье: <b>{stats['hp']}/{stats['max_hp']}</b> | 💰 Золото: <b>{user.gold}</b>{pts_notice}{quests_block}"
    )
    kb_markup = get_tavern_kb(user.stat_points, q_badge)
    if is_edit and not getattr(message, "photo", None):
        await message.edit_text(text, reply_markup=kb_markup, parse_mode="HTML")
    else:
        await send_message_with_optional_art(message, text, reply_markup=kb_markup, image_name="tavern.jpg")


@router.callback_query(F.data == "menu:tavern")
async def cb_tavern(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await show_tavern(callback.message, user, is_edit=False)
    await callback.answer()


@router.callback_query(F.data == "menu:rest")
async def cb_rest(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    if user.hp >= user.max_hp:
        await callback.answer("Вы и так полны сил!", show_alert=False)
        return
    ok, msg = await heal_user_full(callback.from_user.id, cost=10)
    await callback.answer(msg, show_alert=not ok)
    if ok:
        user = await get_user(callback.from_user.id)
        await show_tavern(callback.message, user, is_edit=True)


@router.callback_query(F.data == "menu:profile")
async def cb_profile(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    stats = calculate_total_stats(user)
    class_name = CLASSES_DATA[user.char_class]["name"]
    sub_name = CLASSES_DATA[user.char_class]["subclasses"][user.subclass]["name"]
    next_exp = user.level * 100

    equipped_lines = [f"• {format_inv_item_name(inv)}" for inv in user.inventory if inv.is_equipped]
    eq_text = "\n".join(equipped_lines) if equipped_lines else "<i>Ничего не надето</i>"

    elem_lines = [f"{ELEMENT_LABELS.get(k, k)}: +{v}" for k, v in stats["elem_bonuses"].items()]
    elem_str = f"\n✨ Стихии оружия: <b>{', '.join(elem_lines)}</b>" if elem_lines else ""

    text = (
        f"👤 <b>ХАРАКТЕРИСТИКИ ГЕРОЯ</b>\n\n"
        f"Класс: {class_name} ({sub_name})\n"
        f"Уровень: <b>{user.level}</b> (Опыт: {user.exp}/{next_exp})\n"
        f"💰 Золото: <b>{user.gold}</b> | ✨ Очки навыков: <b>{user.stat_points}</b>\n\n"
        f"❤️ Здоровье (HP): <b>{stats['hp']}/{stats['max_hp']}</b> (+{stats['b_hp']})\n"
        f"⚔️ Мощь (ATK): <b>{stats['atk']}</b> (+{stats['b_atk']}){elem_str}\n"
        f"🛡 Физ. защита (DEF): <b>{stats['armor']}</b> (+{stats['b_arm']})\n"
        f"🔮 Маг. защита (M.DEF): <b>{stats['mdef']}</b> (+{stats['b_mdef']})\n"
        f"🎯 Шанс крита (CRIT): <b>{stats['crit']}%</b>\n\n"
        f"<b>Надетое снаряжение:</b>\n{eq_text}{format_active_quests_block(user)}"
    )

    kb = InlineKeyboardBuilder()
    if user.stat_points > 0:
        kb.button(text=f"⬆️ Распределить очки ({user.stat_points})", callback_data="menu:levelup")
    kb.button(text="🎒 Открыть инвентарь", callback_data="menu:inventory")
    kb.button(text="🔄 Сменить класс", callback_data="restart_char")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "menu:levelup")
async def cb_levelup_menu(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    stats = calculate_total_stats(user)

    text = (
        f"⬆️ <b>ПРОКАЧКА ХАРАКТЕРИСТИК</b>\n\n"
        f"Доступно очков: <b>{user.stat_points}</b>\n\n"
        f"❤️ Здоровье (HP): <b>{stats['max_hp']}</b> (+12 за очко)\n"
        f"⚔️ Мощь (ATK): <b>{stats['atk']}</b> (+2 за очко)\n"
        f"🛡 Физ. защита (DEF): <b>{stats['armor']}</b> (+1 за очко)\n"
        f"🔮 Маг. защита (M.DEF): <b>{stats['mdef']}</b> (+1 за очко)\n"
        f"🎯 Крит (CRIT): <b>{stats['crit']}%</b> (+2% за очко)"
    )

    kb = InlineKeyboardBuilder()
    if user.stat_points > 0:
        kb.button(text="❤️ +12 HP", callback_data="stat_up:hp")
        kb.button(text="⚔️ +2 ATK", callback_data="stat_up:atk")
        kb.button(text="🛡 +1 DEF", callback_data="stat_up:def")
        kb.button(text="🔮 +1 M.DEF", callback_data="stat_up:mdef")
        kb.button(text="🎯 +2% CRIT", callback_data="stat_up:crit")
    kb.button(text="👤 Назад в профиль", callback_data="menu:profile")
    kb.adjust(2, 2, 1, 1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("stat_up:"))
async def cb_stat_up(callback: CallbackQuery):
    _, stat_key = callback.data.split(":")
    ok, msg = await allocate_stat_point(callback.from_user.id, stat_key)
    await callback.answer(msg, show_alert=not ok)
    user = await get_user(callback.from_user.id)
    if user.stat_points > 0:
        await cb_levelup_menu(callback)
    else:
        await cb_profile(callback)


@router.callback_query(F.data == "menu:inventory")
async def cb_inventory(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)

    kb = InlineKeyboardBuilder()
    lines = ["🎒 <b>ИНВЕНТАРЬ</b>\nВыберите предмет, чтобы осмотреть характеристики:\n"]

    if not user.inventory:
        lines.append("<i>Ваш вещмешок пуст.</i>")
    else:
        for inv in user.inventory:
            item = inv.item
            qty_str = f" x{inv.quantity}" if inv.quantity > 1 else ""
            if item.slot in ("junk", "consumable", "material"):
                prefix = "📦"
            elif inv.is_equipped:
                prefix = "✅"
            elif item.allowed_class not in ("all", user.char_class):
                prefix = "🚫"
            else:
                prefix = "⬜"

            disp_name = format_inv_item_name(inv)
            lines.append(f"{prefix} <b>{disp_name}</b>{qty_str}")
            kb.button(text=f"{prefix} {disp_name}{qty_str}", callback_data=f"inspect:{inv.id}")

    kb.button(text="👤 К профилю", callback_data="menu:profile")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("inspect:"))
async def cb_inspect_item(callback: CallbackQuery):
    _, inv_id_str = callback.data.split(":")
    inv_id = int(inv_id_str)
    user = await get_user(callback.from_user.id)
    inv_item = next((i for i in user.inventory if i.id == inv_id), None)

    if not inv_item:
        await callback.answer("Предмет не найден.", show_alert=True)
        await cb_inventory(callback)
        return

    item = inv_item.item
    slot_name = SLOT_LABELS.get(item.slot, item.slot)
    class_req = CLASS_LABELS.get(item.allowed_class, item.allowed_class)
    can_wear = item.allowed_class in ("all", user.char_class)

    eff = get_item_effective_bonuses(inv_item)
    bonuses = []
    if eff["hp"]: bonuses.append(f"❤️ Здоровье (HP): <b>+{eff['hp']}</b>")
    if eff["atk"]: bonuses.append(f"⚔️ Мощь (ATK): <b>+{eff['atk']}</b>")
    if item.elem_type != "none" and eff["elem_dmg"] > 0:
        el_name = ELEMENT_LABELS.get(item.elem_type, item.elem_type)
        bonuses.append(f"✨ Доп. урон ({el_name}): <b>+{eff['elem_dmg']}</b>")
    if eff["armor"]: bonuses.append(f"🛡 Физ. защита (DEF): <b>+{eff['armor']}</b>")
    if eff["mdef"]: bonuses.append(f"🔮 Маг. защита (M.DEF): <b>+{eff['mdef']}</b>")
    stats_block = "\n".join(bonuses) if bonuses else "<i>Не даёт боевых характеристик</i>"

    status_line = ""
    if item.slot not in ("junk", "consumable", "material"):
        if inv_item.is_equipped:
            status_line = "\nСтатус: ✅ <b>Надето на вас</b>"
        elif not can_wear:
            status_line = "\nСтатус: 🚫 <b>Не подходит вашему классу</b>"
        else:
            status_line = "\nСтатус: ⬜ <b>В рюкзаке (можно надеть)</b>"

    text = (
        f"🔍 <b>ОСМОТР ПРЕДМЕТА</b>\n\n"
        f"Название: <b>{format_inv_item_name(inv_item)}</b> (в наличии: {inv_item.quantity} шт.)\n"
        f"Тип: {slot_name}\n"
        f"Требуемый класс: <b>{class_req}</b>{status_line}\n\n"
        f"<b>Характеристики:</b>\n{stats_block}\n\n"
        f"💰 Цена продажи в лавке: <b>{item.price // 2} зол.</b>"
    )

    kb = InlineKeyboardBuilder()
    if item.slot not in ("junk", "consumable", "material") and can_wear:
        btn_text = "Снять снаряжение" if inv_item.is_equipped else "Надеть снаряжение"
        kb.button(text=btn_text, callback_data=f"equip:{inv_item.id}")

    kb.button(text="⬅️ Назад в инвентарь", callback_data="menu:inventory")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("equip:"))
async def cb_equip(callback: CallbackQuery):
    _, inv_id_str = callback.data.split(":")
    result_msg = await toggle_equip_item(callback.from_user.id, int(inv_id_str))
    await callback.answer(result_msg)
    await cb_inventory(callback)
