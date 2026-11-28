import random
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.classes import CLASSES_DATA
from app.game_data.dungeons import SUBCLASS_SKILLS
from app.game_data.gathering import GATHERING_ZONES, ALCHEMY_RECIPES, CRAFT_GEAR_RECIPES
from app.database.requests import get_user, calculate_total_stats, grant_materials, craft_recipe_item, update_quests_progress
from app.handlers.dungeon import ACTIVE_RUNS, render_battle_screen, get_battle_kb
from app.handlers.ui import send_new_step

router = Router()


@router.callback_query(F.data == "menu:gather")
async def cb_gather_main(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    mats = [i for i in user.inventory if i.item.slot == "material"]
    mat_str = ", ".join(f"{i.item.name} ({i.quantity})" for i in mats) if mats else "<i>пока пусто</i>"

    text = (
        "🌲 <b>ВЫЛАЗКИ И РЕМЕСЛО</b>\n\n"
        "Добывайте травы, руду и древесину за стенами таверны, варите зелья или куйте уникальное снаряжение.\n"
        "⚠️ <i>Осторожно: во время сбора на вас могут напасть дикие твари!</i>\n\n"
        f"🎒 <b>Ваши ресурсы:</b> {mat_str}"
    )
    kb = InlineKeyboardBuilder()
    kb.button(text="🌿 Болотные топи (Травы)", callback_data="gather_go:swamp_herbs")
    kb.button(text="⛏ Заброшенная штольня (Руда)", callback_data="gather_go:abandoned_mine")
    kb.button(text="🪓 Проклятый лес (Дерево)", callback_data="gather_go:cursed_woods")
    kb.button(text="🧪 Алхимический котёл (Зелья)", callback_data="craft_menu:alchemy")
    kb.button(text="⚒️ Ремесленный верстак (Оружие/Броня)", callback_data="craft_menu:gear")
    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("gather_go:"))
async def cb_gather_go(callback: CallbackQuery):
    _, z_key = callback.data.split(":")
    zone = GATHERING_ZONES.get(z_key)
    if not zone:
        await callback.answer("Локация не найдена.", show_alert=True)
        return

    user = await get_user(callback.from_user.id)
    stats = calculate_total_stats(user)

    if stats["hp"] <= 10:
        await callback.answer("Вы слишком ранены для вылазки! Отдохните в таверне.", show_alert=True)
        return

    await update_quests_progress(user.tg_id, "gather_run", z_key, 1)

    # Генерируем добычу
    c_code, c_name, c_range = zone["common"]
    c_qty = random.randint(*c_range)
    drops = [(c_code, c_qty)]
    drop_lines = [f"• {c_name}: <b>+{c_qty} шт.</b>"]

    r_code, r_name, r_chance = zone["rare"]
    if random.random() <= r_chance:
        drops.append((r_code, 1))
        drop_lines.append(f"• {r_name}: <b>+1 шт.</b> (Редкая находка!)")

    # Проверяем шанс засады (35%)
    if random.randint(1, 100) <= zone["ambush_chance"]:
        mob = dict(zone["ambush_mob"])
        mob["max_hp"] = mob["hp"]
        sub_info = CLASSES_DATA[user.char_class]["subclasses"][user.subclass]

        ACTIVE_RUNS[user.tg_id] = {
            "dungeon_key": f"gather_{z_key}",
            "dungeon_name": zone["name"],
            "room_idx": 0,
            "total_rooms": 1,
            "subclass": user.subclass,
            "base_dmg_type": sub_info.get("dmg_type", "physical"),
            "player_hp": stats["hp"],
            "player_max_hp": stats["max_hp"],
            "bonus_hp": stats["b_hp"],
            "atk": stats["atk"],
            "armor": stats["armor"],
            "mdef": stats["mdef"],
            "crit": stats["crit"],
            "elem_bonuses": stats["elem_bonuses"],
            "cooldown": 0,
            "enemy": mob,
            "gather_drops": drops,
            "gather_drop_lines": drop_lines
        }

        skill_name = SUBCLASS_SKILLS[user.subclass]["name"]
        intro = [
            f"⚠️ <b>ЗАСАДА!</b> Во время сбора ресурсов на вас напал <b>{mob['name']}</b>!",
            "<i>Победите его, чтобы забрать собранную добычу!</i>"
        ]
        text = render_battle_screen(ACTIVE_RUNS[user.tg_id], intro)
        await send_new_step(callback, text, get_battle_kb(skill_name, 0))
        await callback.answer("Засада во время сбора!")
        return

    # Если засады не было — сразу начисляем ресурсы
    await grant_materials(user.tg_id, drops)
    kb = InlineKeyboardBuilder()
    kb.button(text="🔄 Собрать ещё раз", callback_data=f"gather_go:{z_key}")
    kb.button(text="🌲 К выбору локаций и ремеслу", callback_data="menu:gather")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    res_text = (
        f"🌲 <b>ДОБЫЧА ЗАВЕРШЕНА</b>\n"
        f"Локация: <b>{zone['name']}</b>\n\n"
        f"Вы благополучно собрали ресурсы и вернулись без стычек:\n" + "\n".join(drop_lines)
    )
    await send_new_step(callback, res_text, kb.as_markup())
    await callback.answer("Ресурсы собраны!")


@router.callback_query(F.data.startswith("craft_menu:"))
async def cb_craft_menu(callback: CallbackQuery):
    _, mode = callback.data.split(":")
    user = await get_user(callback.from_user.id)

    recipes = ALCHEMY_RECIPES if mode == "alchemy" else CRAFT_GEAR_RECIPES
    title = "🧪 <b>АЛХИМИЧЕСКИЙ КОТЁЛ</b>" if mode == "alchemy" else "⚒️ <b>РЕМЕСЛЕННЫЙ ВЕРСТАК</b>"
    subtitle = "Сварите целебные зелья из собранных трав:" if mode == "alchemy" else "Скуйте мощное снаряжение из руды и древесины:"

    inv_counts = {}
    for i in user.inventory:
        inv_counts[i.item.code] = inv_counts.get(i.item.code, 0) + i.quantity

    kb = InlineKeyboardBuilder()
    lines = [f"{title} (Золото: <b>{user.gold}</b>)\n", f"{subtitle}\n"]

    for r_key, rec in recipes.items():
        req_parts = [f"{rec['gold']} зол."]
        for m_code, m_name, m_qty in rec["materials"]:
            have = inv_counts.get(m_code, 0)
            req_parts.append(f"{m_name} ({have}/{m_qty})")
        lines.append(f"• <b>{rec['name']}</b>\n  <i>Нужно: {', '.join(req_parts)}</i>\n")
        kb.button(text=f"Создать: {rec['name']}", callback_data=f"craft_do:{mode}:{r_key}")

    kb.button(text="🌲 Назад к вылазкам и ремеслу", callback_data="menu:gather")
    kb.button(text="⬅️ В таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("craft_do:"))
async def cb_craft_do(callback: CallbackQuery):
    _, mode, r_key = callback.data.split(":")
    recipes = ALCHEMY_RECIPES if mode == "alchemy" else CRAFT_GEAR_RECIPES
    rec = recipes.get(r_key)
    if not rec:
        await callback.answer("Рецепт не найден.", show_alert=True)
        return

    ok, msg = await craft_recipe_item(callback.from_user.id, rec)
    await callback.answer(msg, show_alert=True)
    # Обновляем меню крафта с актуальными остатками ресурсов
    callback.data = f"craft_menu:{mode}"
    await cb_craft_menu(callback)
