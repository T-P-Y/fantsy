from sqlalchemy import select
from app.database.models import async_session, User, Item, InventoryItem, UserQuest
from app.game_data.classes import CLASSES_DATA, STARTER_ITEMS_CATALOG
from app.game_data.dungeons import DUNGEON_LOOT_CATALOG
from app.game_data.shop import SHOP_ITEMS_CATALOG, SHOP_ITEM_CODES, FORGE_RECIPES, MAX_UPGRADE_LEVEL
from app.game_data.quests import QUESTS_CATALOG
from app.game_data.gathering import GATHERING_ITEMS_CATALOG


def get_item_effective_bonuses(inv: InventoryItem) -> dict:
    """Возвращает суммарные бонусы предмета с учётом его заточки (+1..+5)."""
    item = inv.item
    lvl = inv.upgrade_level or 0
    up_hp, up_atk, up_arm, up_mdef, up_elem = 0, 0, 0, 0, 0

    if lvl > 0:
        if item.slot == "weapon":
            up_atk = lvl * 3
            if item.elem_type != "none" and item.elem_dmg > 0:
                up_elem = lvl * 2
        elif item.slot == "armor":
            up_hp = lvl * 10
            up_arm = lvl * 2
            up_mdef = lvl * 2
        elif item.slot == "accessory":
            up_hp = lvl * 8
            up_atk = lvl * 1
            up_arm = lvl * 1
            up_mdef = lvl * 1

    return {
        "hp": item.bonus_hp + up_hp,
        "atk": item.bonus_atk + up_atk,
        "armor": item.bonus_armor + up_arm,
        "mdef": item.bonus_mdef + up_mdef,
        "elem_dmg": item.elem_dmg + up_elem,
    }


def format_inv_item_name(inv: InventoryItem) -> str:
    lvl = inv.upgrade_level or 0
    return f"{inv.item.name} +{lvl}" if lvl > 0 else inv.item.name


async def seed_items():
    all_items = STARTER_ITEMS_CATALOG + DUNGEON_LOOT_CATALOG + SHOP_ITEMS_CATALOG + GATHERING_ITEMS_CATALOG
    async with async_session() as session:
        for item_data in all_items:
            exists = await session.scalar(select(Item).where(Item.code == item_data["code"]))
            if not exists:
                session.add(Item(**item_data))
        await session.commit()


async def get_user(tg_id: int) -> User | None:
    async with async_session() as session:
        return await session.get(User, tg_id)


async def get_shop_items() -> list[Item]:
    async with async_session() as session:
        result = await session.scalars(select(Item).where(Item.code.in_(SHOP_ITEM_CODES)))
        return list(result.all())


async def create_character(tg_id: int, username: str | None, char_class: str, subclass_key: str) -> User:
    sub_info = CLASSES_DATA[char_class]["subclasses"][subclass_key]
    async with async_session() as session:
        old_user = await session.get(User, tg_id)
        if old_user:
            await session.delete(old_user)
            await session.flush()

        user = User(
            tg_id=tg_id,
            username=username,
            char_class=char_class,
            subclass=subclass_key,
            hp=sub_info["hp"],
            max_hp=sub_info["hp"],
            attack=sub_info["atk"],
            armor=sub_info["armor"],
            magic_defense=sub_info["mdef"],
            crit_chance=sub_info["crit"],
            stat_points=0,
            gold=50
        )
        session.add(user)
        await session.flush()

        for item_code in sub_info["starter_items"]:
            item = await session.scalar(select(Item).where(Item.code == item_code))
            if item:
                session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=1, is_equipped=True, upgrade_level=0))

        await session.commit()
        return await session.get(User, tg_id)


async def allocate_stat_point(tg_id: int, stat_key: str) -> tuple[bool, str]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user or user.stat_points <= 0:
            return False, "Нет доступных очков характеристик!"

        user.stat_points -= 1
        if stat_key == "hp":
            user.max_hp += 12
            user.hp += 12
            msg = "Живучесть повышена! Макс. HP +12"
        elif stat_key == "atk":
            user.attack += 2
            msg = "Мощь повышена! Атака +2"
        elif stat_key == "def":
            user.armor += 1
            msg = "Стойкость повышена! Физ. защита +1"
        elif stat_key == "mdef":
            user.magic_defense += 1
            msg = "Воля повышена! Маг. защита +1"
        elif stat_key == "crit":
            user.crit_chance += 2
            msg = "Точность повышена! Шанс крита +2%"
        else:
            user.stat_points += 1
            return False, "Неизвестная характеристика."

        await session.commit()
        return True, msg


async def upgrade_inventory_item(tg_id: int, inv_id: int) -> tuple[bool, str]:
    """Улучшает экипировку в Кузнице на +1 за золото и трофеи."""
    async with async_session() as session:
        user = await session.get(User, tg_id)
        inv_item = await session.get(InventoryItem, inv_id)
        if not user or not inv_item or inv_item.user_id != tg_id:
            return False, "Предмет не найден."
        if inv_item.item.slot in ("consumable", "junk"):
            return False, "Этот предмет нельзя улучшить."

        cur_lvl = inv_item.upgrade_level or 0
        if cur_lvl >= MAX_UPGRADE_LEVEL:
            return False, "Достигнут максимальный уровень заточки (+5)!"

        next_lvl = cur_lvl + 1
        recipe = FORGE_RECIPES[next_lvl]
        if user.gold < recipe["gold"]:
            return False, f"Не хватает золота! Нужно {recipe['gold']} зол."

        mat_inv = next((i for i in user.inventory if i.item.code == recipe["mat_code"] and i.quantity >= recipe["mat_qty"]), None)
        if not mat_inv:
            return False, f"Не хватает материалов: {recipe['mat_name']} ({recipe['mat_qty']} шт.)"

        user.gold -= recipe["gold"]
        if mat_inv.quantity > recipe["mat_qty"]:
            mat_inv.quantity -= recipe["mat_qty"]
        else:
            await session.delete(mat_inv)

        inv_item.upgrade_level = next_lvl
        await session.commit()
        return True, f"⚒️ Успех! {inv_item.item.name} теперь +{next_lvl}!"


async def toggle_equip_item(tg_id: int, inv_id: int) -> str:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        inv_item = await session.get(InventoryItem, inv_id)

        if not user or not inv_item or inv_item.user_id != tg_id:
            return "Предмет не найден."

        item = inv_item.item
        if item.slot in ("consumable", "junk", "material"):
            return "Этот предмет нельзя надеть как снаряжение."

        if item.allowed_class not in ("all", user.char_class):
            return "Ваш класс не может носить это снаряжение!"

        if inv_item.is_equipped:
            inv_item.is_equipped = False
            msg = f"Вы сняли: {format_inv_item_name(inv_item)}"
        else:
            for other in user.inventory:
                if other.is_equipped and other.item.slot == item.slot:
                    other.is_equipped = False
            inv_item.is_equipped = True
            msg = f"Вы надели: {format_inv_item_name(inv_item)}"

        await session.commit()
        return msg


async def buy_item(tg_id: int, item_id: int) -> tuple[bool, str]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        item = await session.get(Item, item_id)
        if not user or not item:
            return False, "Товар не найден."
        if user.gold < item.price:
            return False, f"Не хватает золота! Нужно {item.price} зол."

        user.gold -= item.price
        if item.slot in ("consumable", "junk", "material"):
            existing = next((i for i in user.inventory if i.item_id == item.id), None)
            if existing:
                existing.quantity += 1
            else:
                session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=1, is_equipped=False, upgrade_level=0))
        else:
            session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=1, is_equipped=False, upgrade_level=0))

        await session.commit()
        return True, f"Куплено: {item.name} (-{item.price} зол.)"


async def sell_inventory_item(tg_id: int, inv_id: int) -> tuple[bool, str]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        inv_item = await session.get(InventoryItem, inv_id)
        if not user or not inv_item or inv_item.user_id != tg_id:
            return False, "Предмет не найден."
        if inv_item.is_equipped:
            return False, "Сначала снимите эту вещь в инвентаре!"

        lvl = inv_item.upgrade_level or 0
        sell_price = max(1, (inv_item.item.price // 2) + lvl * 15)
        item_name = format_inv_item_name(inv_item)
        user.gold += sell_price

        if inv_item.quantity > 1:
            inv_item.quantity -= 1
        else:
            await session.delete(inv_item)

        await session.commit()
        return True, f"Продано: {item_name} (+{sell_price} зол.)"


async def consume_potion(tg_id: int, code: str = "minor_heal_potion") -> tuple[bool, int]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return False, 0
        inv_item = next((i for i in user.inventory if i.item.code == code and i.quantity > 0), None)
        if not inv_item:
            return False, 0

        heal_amount = inv_item.item.bonus_hp
        if inv_item.quantity > 1:
            inv_item.quantity -= 1
        else:
            await session.delete(inv_item)
        await session.commit()
        return True, heal_amount


async def heal_user_full(tg_id: int, cost: int = 0) -> tuple[bool, str]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return False, "Игрок не найден."
        if user.gold < cost:
            return False, "Недостаточно золота для отдыха!"
        user.gold -= cost
        user.hp = user.max_hp
        await session.commit()
        return True, "Вы отдохнули у очага и полностью восстановили силы!"


async def accept_quest(tg_id: int, quest_code: str) -> tuple[bool, str]:
    if quest_code not in QUESTS_CATALOG:
        return False, "Контракт не найден."
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return False, "Игрок не найден."
        if any(q.quest_code == quest_code for q in user.quests):
            return False, "Этот контракт уже взят!"
        session.add(UserQuest(user_id=tg_id, quest_code=quest_code, progress=0))
        await session.commit()
        return True, f"Контракт принят: {QUESTS_CATALOG[quest_code]['name']}"


async def update_quests_progress(tg_id: int, event_type: str, target: str = "any", amount: int = 1):
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return
        for uq in user.quests:
            q_info = QUESTS_CATALOG.get(uq.quest_code)
            if not q_info or uq.progress >= q_info["required"]:
                continue
            if q_info["goal_type"] == event_type and q_info["target"] in ("any", target):
                uq.progress = min(q_info["required"], uq.progress + amount)
        await session.commit()


async def claim_quest_reward(tg_id: int, quest_code: str) -> tuple[bool, str]:
    q_info = QUESTS_CATALOG.get(quest_code)
    if not q_info:
        return False, "Контракт не найден."
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return False, "Игрок не найден."
        uq = next((q for q in user.quests if q.quest_code == quest_code), None)
        if not uq:
            return False, "Вы не брали этот контракт."
        if uq.progress < q_info["required"]:
            return False, f"Цель ещё не выполнена ({uq.progress}/{q_info['required']})!"

        user.gold += q_info["reward_gold"]
        user.exp += q_info["reward_exp"]
        while user.exp >= user.level * 100:
            user.exp -= user.level * 100
            user.level += 1
            user.stat_points += 3
            user.max_hp += 5
            user.hp = user.max_hp

        item_note = ""
        if q_info.get("reward_item"):
            item = await session.scalar(select(Item).where(Item.code == q_info["reward_item"]))
            if item:
                existing = next((i for i in user.inventory if i.item_id == item.id and item.slot in ("junk", "consumable")), None)
                if existing:
                    existing.quantity += 1
                else:
                    session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=1, is_equipped=False, upgrade_level=0))
                item_note = f" и {item.name}"

        await session.delete(uq)
        await session.commit()
        return True, f"Награда получена: +{q_info['reward_gold']} зол., +{q_info['reward_exp']} XP{item_note}!"


async def save_battle_result(tg_id: int, remaining_base_hp: int, gold_gain: int = 0, exp_gain: int = 0, loot_code: str | None = None) -> tuple[str | None, bool]:
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return None, False

        user.hp = max(1, min(remaining_base_hp, user.max_hp))
        user.gold += gold_gain
        user.exp += exp_gain

        leveled_up = False
        while user.exp >= user.level * 100:
            user.exp -= user.level * 100
            user.level += 1
            user.stat_points += 3
            user.max_hp += 5
            user.hp = user.max_hp
            leveled_up = True

        loot_name = None
        if loot_code:
            item = await session.scalar(select(Item).where(Item.code == loot_code))
            if item:
                loot_name = item.name
                existing = next((i for i in user.inventory if i.item_id == item.id and item.slot in ("junk", "consumable")), None)
                if existing:
                    existing.quantity += 1
                else:
                    session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=1, is_equipped=False, upgrade_level=0))

        await session.commit()
        return loot_name, leveled_up




async def grant_materials(tg_id: int, drops: list[tuple[str, int]]):
    """Начисляет игроку добытые ресурсы (список пар (code, qty))."""
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return
        for code, qty in drops:
            if qty <= 0:
                continue
            item = await session.scalar(select(Item).where(Item.code == code))
            if not item:
                continue
            existing = next((i for i in user.inventory if i.item_id == item.id), None)
            if existing:
                existing.quantity += qty
            else:
                session.add(InventoryItem(user_id=tg_id, item_id=item.id, quantity=qty, is_equipped=False, upgrade_level=0))
        await session.commit()


async def craft_recipe_item(tg_id: int, recipe: dict) -> tuple[bool, str]:
    """Проверяет золото и ресурсы по рецепту, списывает их и выдаёт готовый предмет."""
    async with async_session() as session:
        user = await session.get(User, tg_id)
        if not user:
            return False, "Игрок не найден."
        if user.gold < recipe["gold"]:
            return False, f"Не хватает золота! Нужно {recipe['gold']} зол."

        # Проверяем наличие всех ингредиентов
        for mat_code, mat_name, req_qty in recipe["materials"]:
            have_qty = sum(i.quantity for i in user.inventory if i.item.code == mat_code)
            if have_qty < req_qty:
                return False, f"Не хватает ресурса: {mat_name} ({have_qty}/{req_qty} шт.)"

        res_item = await session.scalar(select(Item).where(Item.code == recipe["result_code"]))
        if not res_item:
            return False, "Ошибка рецепта: предмет не найден в базе."

        # Списываем золото и материалы
        user.gold -= recipe["gold"]
        for mat_code, _, req_qty in recipe["materials"]:
            mat_inv = next((i for i in user.inventory if i.item.code == mat_code and i.quantity >= req_qty), None)
            if mat_inv:
                if mat_inv.quantity > req_qty:
                    mat_inv.quantity -= req_qty
                else:
                    await session.delete(mat_inv)

        # Выдаём результат
        if res_item.slot in ("consumable", "junk", "material"):
            existing = next((i for i in user.inventory if i.item_id == res_item.id), None)
            if existing:
                existing.quantity += 1
            else:
                session.add(InventoryItem(user_id=tg_id, item_id=res_item.id, quantity=1, is_equipped=False, upgrade_level=0))
        else:
            session.add(InventoryItem(user_id=tg_id, item_id=res_item.id, quantity=1, is_equipped=False, upgrade_level=0))

        await session.commit()
        return True, f"✨ Создано: {res_item.name}!"


def calculate_total_stats(user: User) -> dict:
    b_hp, b_atk, b_arm, b_mdef = 0, 0, 0, 0
    elem_bonuses: dict[str, int] = {}

    for i in user.inventory:
        if i.is_equipped:
            eff = get_item_effective_bonuses(i)
            b_hp += eff["hp"]
            b_atk += eff["atk"]
            b_arm += eff["armor"]
            b_mdef += eff["mdef"]
            if i.item.elem_type != "none" and eff["elem_dmg"] > 0:
                elem_bonuses[i.item.elem_type] = elem_bonuses.get(i.item.elem_type, 0) + eff["elem_dmg"]

    return {
        "max_hp": user.max_hp + b_hp,
        "hp": min(user.hp + b_hp, user.max_hp + b_hp),
        "atk": user.attack + b_atk,
        "armor": user.armor + b_arm,
        "mdef": user.magic_defense + b_mdef,
        "crit": user.crit_chance,
        "b_hp": b_hp,
        "b_atk": b_atk,
        "b_arm": b_arm,
        "b_mdef": b_mdef,
        "elem_bonuses": elem_bonuses
    }
