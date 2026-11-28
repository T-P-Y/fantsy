import random
import logging
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.game_data.classes import CLASSES_DATA
from app.game_data.dungeons import DUNGEONS, SUBCLASS_SKILLS, ELEMENT_LABELS
from app.game_data.events import RANDOM_EVENTS
from app.database.models import async_session, User
from app.database.requests import get_user, calculate_total_stats, save_battle_result, consume_potion, update_quests_progress, grant_materials
from app.handlers.tavern import show_tavern
from app.handlers.ui import send_new_step

router = Router()

DUNGEON_IMAGES = {
    "abandoned_crypt": "crypt.jpg",
    "ashen_rift": "rift.jpg",
    "frost_citadel": "citadel.jpg",
    "ashen_throne": "throne.jpg",
}

ACTIVE_RUNS: dict[int, dict] = {}


def calc_elemental_mult(elem: str, enemy: dict) -> tuple[float, str]:
    if elem in enemy.get("weakness", []):
        return 1.5, " (Уязвимость!)"
    if elem in enemy.get("resist", []):
        return 0.5, " (Сопротивление)"
    return 1.0, ""


def render_hp_bar(cur: int, max_hp: int, length: int = 10) -> str:
    cur = max(0, cur)
    max_hp = max(1, max_hp)
    ratio = cur / max_hp
    filled = round(ratio * length)
    if cur > 0 and filled == 0:
        filled = 1
    if ratio > 0.6:
        color = "🟩"
    elif ratio > 0.3:
        color = "🟨"
    else:
        color = "🟥"
    bar = color * filled + "⬛" * (length - filled)
    pct = int(ratio * 100)
    return f"{bar} <b>{cur}/{max_hp}</b> ({pct}%)"


def format_cd_bar(cooldown: int, max_cd: int = 3) -> str:
    filled = max(0, max_cd - cooldown)
    return "🟩" * filled + "⬜" * cooldown


def get_battle_kb(skill_name: str, cooldown: int):
    kb = InlineKeyboardBuilder()
    kb.button(text="⚔️ Атака", callback_data="combat:attack")
    if cooldown > 0:
        bar = format_cd_bar(cooldown)
        kb.button(text=f"🔒 Перезарядка: {cooldown} х. {bar}", callback_data="combat:cd")
    else:
        kb.button(text=f"✨ {skill_name} [ГОТОВ]", callback_data="combat:skill")
    kb.button(text="🧪 Малое зелье (+45)", callback_data="combat:potion_minor")
    kb.button(text="🍷 Большой эликсир (+110)", callback_data="combat:potion_major")
    kb.button(text="🏃 Сбежать в таверну", callback_data="combat:flee")
    kb.adjust(1, 1, 2, 1)
    return kb.as_markup()


def render_battle_screen(run: dict, log_lines: list[str]) -> str:
    enemy = run["enemy"]
    log_text = "\n".join(log_lines[-5:])
    status_effects = []
    if enemy.get("burn", 0) > 0:
        status_effects.append(f"🔥 Горение ({enemy['burn']} х.)")
    if enemy.get("chill", 0) > 0:
        status_effects.append(f"❄️ Заморозка ({enemy['chill']} х.)")
    if enemy.get("stun", 0) > 0:
        status_effects.append("💫 Оглушён")
    eff_str = f"\nЭффекты на враге: {', '.join(status_effects)}" if status_effects else ""

    weak_list = [ELEMENT_LABELS.get(w, w) for w in enemy.get("weakness", [])]
    weak_str = f" | Слабость: {', '.join(weak_list)}" if weak_list else ""

    sk_name = SUBCLASS_SKILLS[run["subclass"]]["name"]
    cd = run.get("cooldown", 0)
    if cd > 0:
        sk_status = f"🔒 {sk_name}: <b>Перезарядка {cd} х.</b> {format_cd_bar(cd)}"
    else:
        sk_status = f"✨ {sk_name}: <b>ГОТОВ К ПРИМЕНЕНИЮ!</b>"

    enemy_hp_bar = render_hp_bar(enemy["hp"], enemy["max_hp"])
    player_hp_bar = render_hp_bar(run["player_hp"], run["player_max_hp"])

    return (
        f"🕯 <b>{run['dungeon_name']} — Комната {run['room_idx'] + 1}/{run['total_rooms']}</b>\n\n"
        f"👹 Враг: <b>{enemy['name']}</b>\n"
        f"❤️ {enemy_hp_bar}\n"
        f"🛡 DEF: {enemy['armor']} | 🔮 M.DEF: {enemy.get('mdef', 0)}{weak_str}{eff_str}\n\n"
        f"🧙‍♂️ Ваше здоровье:\n"
        f"💚 {player_hp_bar}\n"
        f"{sk_status}\n\n"
        f"📜 <b>Ход боя:</b>\n{log_text}"
    )


@router.callback_query(F.data == "menu:dungeons")
async def cb_dungeons_list(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    stats = calculate_total_stats(user)

    kb = InlineKeyboardBuilder()
    lines = [
        "🕯 <b>ПОДЗЕМЕЛЬЯ ПЕПЕЛЬНЫХ ЗЕМЕЛЬ</b>\n",
        f"Ваше текущее здоровье: ❤️ <b>{stats['hp']}/{stats['max_hp']}</b>\n",
        "Выберите место для вылазки:"
    ]
    for d_key, d_data in DUNGEONS.items():
        req_lvl = d_data.get("min_level", 1)
        lock_mark = "🔒" if user.level < req_lvl else "⚔️"
        lines.append(f"\n{lock_mark} <b>{d_data['name']}</b> (Треб. ур.: {req_lvl}+)\n<i>{d_data['desc']}</i>")
        kb.button(text=f"{lock_mark} {d_data['name']} ({req_lvl}+ ур.)", callback_data=f"dungeon_enter:{d_key}")

    kb.button(text="⬅️ Вернуться в таверну", callback_data="menu:tavern")
    kb.adjust(1)

    await callback.message.edit_text("\n".join(lines), reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("dungeon_enter:"))
async def cb_dungeon_enter(callback: CallbackQuery):
    _, d_key = callback.data.split(":")
    user = await get_user(callback.from_user.id)
    stats = calculate_total_stats(user)

    if stats["hp"] <= 10:
        await callback.answer("Вы слишком ранены! Сначала отдохните в таверне.", show_alert=True)
        return

    dungeon = DUNGEONS[d_key]
    req_lvl = dungeon.get("min_level", 1)
    if user.level < req_lvl:
        await callback.answer(f"Сюда пускают только с {req_lvl}-го уровня! Ваш уровень: {user.level}.", show_alert=True)
        return

    first_mob = dict(dungeon["rooms"][0])
    first_mob["max_hp"] = first_mob["hp"]
    sub_info = CLASSES_DATA[user.char_class]["subclasses"][user.subclass]

    ACTIVE_RUNS[user.tg_id] = {
        "dungeon_key": d_key,
        "dungeon_name": dungeon["name"],
        "room_idx": 0,
        "total_rooms": len(dungeon["rooms"]),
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
        "enemy": first_mob
    }

    skill_name = SUBCLASS_SKILLS[user.subclass]["name"]
    text = render_battle_screen(ACTIVE_RUNS[user.tg_id], [f"Вы спустились в {dungeon['name']}. Путь преграждает {first_mob['name']}!"])
    await send_new_step(callback, text, get_battle_kb(skill_name, 0), image_name=DUNGEON_IMAGES.get(d_key))
    await callback.answer()


@router.callback_query(F.data == "combat:cd")
async def cb_combat_cd(callback: CallbackQuery):
    run = ACTIVE_RUNS.get(callback.from_user.id)
    if run and run.get("cooldown", 0) > 0:
        sk_name = SUBCLASS_SKILLS[run["subclass"]]["name"]
        await callback.answer(f"🔒 «{sk_name}» перезаряжается! Осталось ходов: {run['cooldown']}.", show_alert=False)
    else:
        await callback.answer("Навык ещё перезаряжается!", show_alert=False)


@router.callback_query(F.data == "combat:flee")
async def cb_combat_flee(callback: CallbackQuery):
    run = ACTIVE_RUNS.pop(callback.from_user.id, None)
    if run:
        base_hp = max(1, run["player_hp"] - run["bonus_hp"])
        await save_battle_result(callback.from_user.id, remaining_base_hp=base_hp)
    user = await get_user(callback.from_user.id)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await callback.answer("Вы еле унесли ноги обратно в таверну!")
    await show_tavern(callback.message, user, is_edit=False)


@router.callback_query(F.data.in_({"combat:attack", "combat:skill", "combat:potion_minor", "combat:potion_major"}))
async def cb_combat_turn(callback: CallbackQuery):
    user_id = callback.from_user.id
    run = ACTIVE_RUNS.get(user_id)
    if not run:
        await callback.answer("Бой уже завершён.", show_alert=True)
        return

    _, action = callback.data.split(":")
    enemy = run["enemy"]
    sub = run["subclass"]
    skill_info = SUBCLASS_SKILLS[sub]
    logs = []

    if action == "skill" and run["cooldown"] > 0:
        await callback.answer("Навык на перезарядке!")
        return

    if action in ("potion_minor", "potion_major"):
        pot_code = "minor_heal_potion" if action == "potion_minor" else "major_heal_potion"
        ok, heal_val = await consume_potion(user_id, pot_code)
        if not ok:
            await callback.answer("У вас нет этого зелья! Купите его в Лавке.", show_alert=True)
            return
        run["player_hp"] = min(run["player_max_hp"], run["player_hp"] + heal_val)
        logs.append(f"🧪 Вы выпили зелье и восстановили <b>+{heal_val} HP</b>!")
    else:
        crit_chance = run["crit"] * 2 if (action == "skill" and sub == "druid_cat") else run["crit"]
        is_crit = random.randint(1, 100) <= crit_chance
        crit_mult = 1.5 if is_crit else 1.0
        crit_txt = " (КРИТ!)" if is_crit else ""

        if action == "attack":
            b_type = run["base_dmg_type"]
            def_stat = enemy["armor"] if b_type == "physical" else enemy.get("mdef", 0)
            el_mult, el_note = calc_elemental_mult(b_type, enemy)
            dmg = max(1, int(run["atk"] * crit_mult * el_mult) - def_stat)
            enemy["hp"] -= dmg
            logs.append(f"⚔️ Вы нанесли <b>{dmg}</b> урона{crit_txt}{el_note}.")

            for el_key, el_val in run.get("elem_bonuses", {}).items():
                w_mult, w_note = calc_elemental_mult(el_key, enemy)
                w_dmg = max(1, int(el_val * w_mult))
                enemy["hp"] -= w_dmg
                el_label = ELEMENT_LABELS.get(el_key, el_key)
                logs.append(f"✨ {el_label}: <b>+{w_dmg}</b> доп. урона{w_note}.")

            if sub == "ranger_beastmaster":
                pet_dmg = max(1, int(run["atk"] * 0.45) - enemy["armor"])
                enemy["hp"] -= pet_dmg
                logs.append(f"🐺 Лютоволк терзает врага на <b>{pet_dmg}</b> физ. урона.")
        else:
            run["cooldown"] = 3
            sk_elem = skill_info["elem"]
            el_mult, el_note = calc_elemental_mult(sk_elem, enemy)
            def_stat = enemy["armor"] if sk_elem == "physical" else enemy.get("mdef", 0)

            if sub == "warrior_guardian":
                dmg = max(1, int(run["atk"] * 1.1 * crit_mult) - def_stat)
                enemy["hp"] -= dmg
                enemy["stun"] = 1
                logs.append(f"🛡 Удар щитом оглушил врага на <b>{dmg}</b> урона!")
            elif sub == "warrior_berserker":
                dmg = max(1, int(run["atk"] * 1.8 * crit_mult) - def_stat)
                enemy["hp"] -= dmg
                logs.append(f"🪓 Кровавая жатва нанесла <b>{dmg}</b> урона!")
            elif sub == "ranger_sniper":
                dmg = max(1, int(run["atk"] * 1.7 * crit_mult))
                enemy["hp"] -= dmg
                logs.append(f"🎯 Выстрел в сердце (игнор DEF) на <b>{dmg}</b> урона!")
            elif sub == "ranger_beastmaster":
                dmg = max(1, int(run["atk"] * 1.6 * crit_mult) - def_stat)
                enemy["hp"] -= dmg
                logs.append(f"🐺 Вы и лютоволк нанесли <b>{dmg}</b> урона!")
            elif sub == "mage_fire":
                dmg = max(1, int(run["atk"] * 1.5 * crit_mult * el_mult) - def_stat)
                enemy["hp"] -= dmg
                enemy["burn"] = 2
                logs.append(f"🔥 Огненный шар нанёс <b>{dmg}</b> урона{el_note} и поджёг врага!")
            elif sub == "mage_ice":
                dmg = max(1, int(run["atk"] * 1.3 * crit_mult * el_mult) - def_stat)
                enemy["hp"] -= dmg
                enemy["chill"] = 2
                logs.append(f"❄️ Ледяные оковы нанесли <b>{dmg}</b> урона{el_note} и сковали врага!")
            elif sub == "druid_bear":
                heal = int(run["player_max_hp"] * 0.25)
                run["player_hp"] = min(run["player_max_hp"], run["player_hp"] + heal)
                dmg = max(1, int(run["atk"] * crit_mult * el_mult) - def_stat)
                enemy["hp"] -= dmg
                logs.append(f"🐻 Рёв восстановил <b>{heal} HP</b>, удар нанёс <b>{dmg}</b> урона{el_note}!")
            elif sub == "druid_cat":
                dmg = max(1, int(run["atk"] * 1.65 * crit_mult) - def_stat)
                enemy["hp"] -= dmg
                logs.append(f"🐆 Смертельный выпад нанёс <b>{dmg}</b> урона{crit_txt}!")

    if enemy["hp"] > 0 and enemy.get("burn", 0) > 0:
        b_mult, _ = calc_elemental_mult("fire", enemy)
        burn_dmg = max(2, int(run["atk"] * 0.4 * b_mult))
        enemy["hp"] -= burn_dmg
        enemy["burn"] -= 1
        logs.append(f"🔥 Пламя наносит врагу ещё <b>{burn_dmg}</b> урона.")

    if enemy["hp"] <= 0:
        await update_quests_progress(user_id, "kill_mob", run["dungeon_key"], 1)
        if enemy.get("is_boss"):
            await update_quests_progress(user_id, "kill_boss", run["dungeon_key"], 1)

        dungeon = DUNGEONS.get(run["dungeon_key"])
        next_idx = run["room_idx"] + 1

        if next_idx < run["total_rooms"]:
            run["room_idx"] = next_idx
            next_mob = dict(dungeon["rooms"][next_idx])
            next_mob["max_hp"] = next_mob["hp"]
            run["enemy"] = next_mob
            if run["cooldown"] > 0:
                run["cooldown"] -= 1

            if random.randint(1, 100) <= 45:
                ev_key = random.choice(list(RANDOM_EVENTS.keys()))
                ev = RANDOM_EVENTS[ev_key]
                ev_kb = InlineKeyboardBuilder()
                for opt in ev["options"]:
                    ev_kb.button(text=opt["label"], callback_data=f"event_choice:{ev_key}:{opt['id']}")
                ev_kb.adjust(1)

                ev_text = (
                    f"💀 <b>{enemy['name']} повержен!</b>\n\n"
                    f"🎲 <b>СЛУЧАЙНОЕ СОБЫТИЕ</b>\n"
                    f"<b>{ev['title']}</b>\n\n"
                    f"<i>{ev['desc']}</i>\n\n"
                    f"🧙‍♂️ Ваше HP: <b>{run['player_hp']}/{run['player_max_hp']}</b>"
                )
                await send_new_step(callback, ev_text, ev_kb.as_markup())
                await callback.answer("Неожиданная встреча!")
                return

            logs.append(f"💀 <b>{enemy['name']} повержен!</b>")
            logs.append(f"🚪 Вы идёте дальше. Впереди: <b>{next_mob['name']}</b>!")
            text = render_battle_screen(run, logs)
            await send_new_step(callback, text, get_battle_kb(skill_info["name"], run["cooldown"]))
            await callback.answer("Враг повержен!")
            return
        else:
            ACTIVE_RUNS.pop(user_id, None)
            if "gather_drops" in run:
                await grant_materials(user_id, run["gather_drops"])
                await update_quests_progress(user_id, "gather_ambush", run["dungeon_key"], 1)
                base_hp = max(1, run["player_hp"] - run["bonus_hp"])
                _, leveled_up = await save_battle_result(user_id, remaining_base_hp=base_hp, gold_gain=12, exp_gain=20)
                win_lines = [
                    "🏆 <b>ЗАСАДА ОТБИТА!</b>\n",
                    f"Вы одолели <b>{enemy['name']}</b> и забрали собранные ресурсы:\n"
                ] + run.get("gather_drop_lines", []) + ["\n💰 Трофейное золото: <b>+12</b> | ✨ Опыт: <b>+20</b>"]
                if leveled_up:
                    win_lines.append("\n🆙 <b>НОВЫЙ УРОВЕНЬ! (+3 очка характеристик)</b>")
                kb = InlineKeyboardBuilder()
                kb.button(text="🌲 К вылазкам и ремеслу", callback_data="menu:gather")
                kb.button(text="🍺 Вернуться в таверну", callback_data="menu:tavern")
                kb.adjust(1)
                await send_new_step(callback, "\n".join(win_lines), kb.as_markup())
                await callback.answer("Победа в засаде!")
                return

            await update_quests_progress(user_id, "clear_dungeon", run["dungeon_key"], 1)

            gold_won = random.randint(*dungeon["gold_reward"])
            exp_won = dungeon["exp_reward"]
            dropped_code = random.choice(dungeon["loot_pool"]) if random.random() <= 0.75 else None
            base_hp = max(1, run["player_hp"] - run["bonus_hp"])

            loot_name, leveled_up = await save_battle_result(
                user_id, remaining_base_hp=base_hp, gold_gain=gold_won, exp_gain=exp_won, loot_code=dropped_code
            )

            win_lines = [
                "🏆 <b>ПОДЗЕМЕЛЬЕ ЗАЧИЩЕНО!</b>\n",
                f"Вы сокрушили босса <b>{enemy['name']}</b> и выбрались на поверхность живым!\n",
                f"💰 Добыто золота: <b>+{gold_won}</b>",
                f"✨ Получено опыта: <b>+{exp_won}</b>"
            ]
            if loot_name:
                win_lines.append(f"🎁 Трофей: <b>{loot_name}</b>")
            if leveled_up:
                win_lines.append("\n🆙 <b>НОВЫЙ УРОВЕНЬ! (+3 очка характеристик)</b> Загляните в Профиль, чтобы распределить их!")

            kb = InlineKeyboardBuilder()
            kb.button(text="🍺 Вернуться в таверну", callback_data="menu:tavern")
            await send_new_step(callback, "\n".join(win_lines), kb.as_markup())
            await callback.answer("Победа!")
            return

    if enemy.get("stun", 0) > 0:
        enemy["stun"] -= 1
        logs.append(f"💫 {enemy['name']} оглушён и пропускает ход!")
    else:
        if sub == "druid_cat" and random.randint(1, 100) <= 20:
            logs.append("💨 Вы ловко уклонились от атаки врага!")
        else:
            mob_atk = enemy["atk"]
            if enemy.get("chill", 0) > 0:
                mob_atk = max(1, mob_atk // 2)
                enemy["chill"] -= 1
            m_type = enemy.get("dmg_type", "physical")
            p_def = run["armor"] if m_type == "physical" else run["mdef"]
            m_label = ELEMENT_LABELS.get(m_type, m_type)
            mob_dmg = max(1, mob_atk - p_def)
            run["player_hp"] -= mob_dmg
            logs.append(f"🩸 {enemy['name']} бьёт ({m_label}) и наносит <b>{mob_dmg}</b> урона.")

    if run["player_hp"] <= 0:
        ACTIVE_RUNS.pop(user_id, None)
        await save_battle_result(user_id, remaining_base_hp=1)

        kb = InlineKeyboardBuilder()
        kb.button(text="🍺 Очнуться в таверне", callback_data="menu:tavern")
        await send_new_step(
            callback,
            "☠️ <b>ВЫ ПАЛИ В БОЮ...</b>\n\n"
            f"<b>{enemy['name']}</b> оказался сильнее. Могильщики подобрали ваше бесчувственное тело и дотащили до таверны.\n"
            "<i>Здоровье упало до минимума. Отдохните у очага перед новым походом!</i>",
            kb.as_markup()
        )
        await callback.answer("Вы погибли в подземелье...")
        return

    if run["cooldown"] > 0:
        run["cooldown"] -= 1

    text = render_battle_screen(run, logs)
    await send_new_step(callback, text, get_battle_kb(skill_info["name"], run["cooldown"]))
    await callback.answer()


@router.callback_query(F.data.startswith("event_choice:"))
async def cb_event_choice(callback: CallbackQuery):
    user_id = callback.from_user.id
    run = ACTIVE_RUNS.get(user_id)
    if not run:
        await callback.answer("Вылазка уже завершена.", show_alert=True)
        return

    _, ev_key, choice = callback.data.split(":")
    skill_info = SUBCLASS_SKILLS[run["subclass"]]
    next_mob = run["enemy"]
    outcome_lines = []

    if choice == "leave":
        outcome_lines.append("🚶 Вы решили не испытывать судьбу и осторожно двинулись дальше.")
    elif ev_key == "blood_altar" and choice == "sacrifice":
        hp_cost = max(5, int(run["player_hp"] * 0.15))
        run["player_hp"] = max(1, run["player_hp"] - hp_cost)
        atk_gain = max(3, int(run["atk"] * 0.25))
        run["atk"] += atk_gain
        outcome_lines.append(f"🩸 Вы окропили алтарь кровью (-{hp_cost} HP) и обрели ярость (<b>+{atk_gain} ATK</b> до конца подземелья)!")
    elif ev_key == "trapped_chest" and choice == "open":
        if random.randint(1, 100) <= 60:
            gold_found = random.randint(35, 70)
            async with async_session() as session:
                u = await session.get(User, user_id)
                if u:
                    u.gold += gold_found
                    await session.commit()
            outcome_lines.append(f"💰 Замок поддался! Внутри лежал кошель с <b>+{gold_found} зол.</b>!")
        else:
            trap_dmg = random.randint(15, 25)
            run["player_hp"] = max(1, run["player_hp"] - trap_dmg)
            outcome_lines.append(f"☠️ Сработала ядовитая игла! Вы потеряли <b>-{trap_dmg} HP</b>, а сундук оказался пуст.")
    elif ev_key == "light_fountain" and choice == "drink":
        heal = max(15, int(run["player_max_hp"] * 0.30))
        run["player_hp"] = min(run["player_max_hp"], run["player_hp"] + heal)
        run["cooldown"] = 0
        outcome_lines.append(f"⛲ Светлая вода исцелила <b>+{heal} HP</b> и полностью восстановила перезарядку навыка!")
    elif ev_key == "shadow_alchemist" and choice == "buy":
        bought = False
        async with async_session() as session:
            u = await session.get(User, user_id)
            if u and u.gold >= 20:
                u.gold -= 20
                await session.commit()
                bought = True
        if not bought:
            outcome_lines.append("💸 Алхимик усмехнулся: «У тебя нет 20 золотых, нищеброд!» — и растворился во тьме.")
        else:
            if random.randint(1, 100) <= 50:
                run["player_hp"] = run["player_max_hp"]
                outcome_lines.append("🧪 Эликсир обжёг горло, но <b>полностью восстановил ваше здоровье</b>!")
            else:
                run["armor"] += 3
                run["mdef"] += 3
                outcome_lines.append("🛡 Ваша кожа затвердела как камень: <b>+3 DEF и +3 M.DEF</b> до конца подземелья!")

    outcome_lines.append(f"🚪 Впереди следующая комната: <b>{next_mob['name']}</b>!")
    text = render_battle_screen(run, outcome_lines)
    await send_new_step(callback, text, get_battle_kb(skill_info["name"], run["cooldown"]))
    await callback.answer()
