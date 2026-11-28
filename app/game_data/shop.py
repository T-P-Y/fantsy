SHOP_ITEMS_CATALOG = [
    # Расходники
    {"code": "minor_heal_potion", "name": "🧪 Малое зелье крови (+45 HP)", "slot": "consumable", "allowed_class": "all", "bonus_hp": 45, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 25},
    {"code": "major_heal_potion", "name": "🍷 Большой эликсир крови (+110 HP)", "slot": "consumable", "allowed_class": "all", "bonus_hp": 110, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 60},

    # Аксессуары и экипировка
    {"code": "traveler_amulet", "name": "📿 Оберег Пепельного тракта", "slot": "accessory", "allowed_class": "all", "bonus_hp": 25, "bonus_atk": 2, "bonus_armor": 2, "bonus_mdef": 3, "elem_type": "holy", "elem_dmg": 3, "price": 80},
    {"code": "blood_ruby_ring", "name": "💍 Перстень багровой жатвы", "slot": "accessory", "allowed_class": "all", "bonus_hp": 45, "bonus_atk": 4, "bonus_armor": 3, "bonus_mdef": 4, "elem_type": "fire", "elem_dmg": 4, "price": 150},
    {"code": "brigandine_armor", "name": "🛡 Клёпаная бригантина", "slot": "armor", "allowed_class": "warrior", "bonus_hp": 30, "bonus_atk": 1, "bonus_armor": 5, "bonus_mdef": 2, "elem_type": "none", "elem_dmg": 0, "price": 85},
    {"code": "shadow_vest", "name": "🧥 Доспех ночного ловчего", "slot": "armor", "allowed_class": "ranger", "bonus_hp": 20, "bonus_atk": 4, "bonus_armor": 4, "bonus_mdef": 3, "elem_type": "none", "elem_dmg": 0, "price": 85},
    {"code": "bloodweaver_robe", "name": "👘 Одеяние ткача скверны", "slot": "armor", "allowed_class": "mage", "bonus_hp": 15, "bonus_atk": 6, "bonus_armor": 2, "bonus_mdef": 6, "elem_type": "none", "elem_dmg": 0, "price": 85},
    {"code": "barkskin_vestment", "name": "🌿 Облачение древесной коры", "slot": "armor", "allowed_class": "druid", "bonus_hp": 35, "bonus_atk": 2, "bonus_armor": 4, "bonus_mdef": 5, "elem_type": "none", "elem_dmg": 0, "price": 85},
]

SHOP_ITEM_CODES = [item["code"] for item in SHOP_ITEMS_CATALOG]

MAX_UPGRADE_LEVEL = 5

# Рецепты заточки на каждый следующий уровень (+1 .. +5)
FORGE_RECIPES = {
    1: {"gold": 40, "mat_code": "rotten_bone", "mat_name": "Проклятая кость", "mat_qty": 1},
    2: {"gold": 75, "mat_code": "rotten_bone", "mat_name": "Проклятая кость", "mat_qty": 2},
    3: {"gold": 120, "mat_code": "infernal_heart", "mat_name": "🔥 Сердце инфернала", "mat_qty": 1},
    4: {"gold": 180, "mat_code": "infernal_heart", "mat_name": "🔥 Сердце инфернала", "mat_qty": 2},
    5: {"gold": 260, "mat_code": "dragon_scale", "mat_name": "❄️ Чешуя ледяного дракона", "mat_qty": 1},
}
