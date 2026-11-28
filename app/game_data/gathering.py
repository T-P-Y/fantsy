GATHERING_ITEMS_CATALOG = [
    # Ресурсы для сбора (slot = "material")
    {"code": "blood_moss", "name": "🌿 Кровавый мох", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 8},
    {"code": "ashen_root", "name": "🌱 Пепельный корень", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 18},
    {"code": "iron_ore", "name": "🪨 Железная руда", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 10},
    {"code": "dark_obsidian", "name": "💎 Тёмный обсидиан", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 24},
    {"code": "cursed_wood", "name": "🪵 Проклятая древесина", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 10},
    {"code": "ashen_oak_core", "name": "🌳 Сердцевина пепельного дуба", "slot": "material", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 24},

    # Крафтовая экипировка (Тир 3-4)
    {"code": "obsidian_cleaver", "name": "💀 Обсидиановый колун Скверны", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 25, "bonus_atk": 15, "bonus_armor": 3, "bonus_mdef": 3, "elem_type": "shadow", "elem_dmg": 9, "price": 210},
    {"code": "ashen_longbow", "name": "🔥 Длинный лук пепельного дуба", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 20, "bonus_atk": 16, "bonus_armor": 2, "bonus_mdef": 4, "elem_type": "fire", "elem_dmg": 10, "price": 210},
    {"code": "runic_oak_staff", "name": "✨ Рунный посох Древнего Света", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 20, "bonus_atk": 18, "bonus_armor": 2, "bonus_mdef": 8, "elem_type": "holy", "elem_dmg": 11, "price": 210},
    {"code": "heartwood_totem", "name": "🌿 Тотем живого корня", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 50, "bonus_atk": 12, "bonus_armor": 6, "bonus_mdef": 7, "elem_type": "nature", "elem_dmg": 9, "price": 210},
    {"code": "obsidian_hauberk", "name": "🛡 Обсидиановая кольчуга", "slot": "armor", "allowed_class": "all", "bonus_hp": 45, "bonus_atk": 2, "bonus_armor": 7, "bonus_mdef": 7, "elem_type": "none", "elem_dmg": 0, "price": 195},
]

GATHERING_ZONES = {
    "swamp_herbs": {
        "name": "🌿 Болотные топи (Сбор трав)",
        "desc": "Влажные трясины, где растут целебные и алхимические травы.",
        "common": ("blood_moss", "🌿 Кровавый мох", (2, 4)),
        "rare": ("ashen_root", "🌱 Пепельный корень", 0.35),
        "ambush_chance": 35,
        "ambush_mob": {
            "name": "Болотный топтун", "hp": 55, "atk": 11, "armor": 2, "mdef": 2,
            "dmg_type": "nature", "weakness": ["fire"], "resist": ["nature"], "is_boss": False
        }
    },
    "abandoned_mine": {
        "name": "⛏ Заброшенная штольня (Руда)",
        "desc": "Обрушенные туннели с жилами железа и вулканического обсидиана.",
        "common": ("iron_ore", "🪨 Железная руда", (2, 4)),
        "rare": ("dark_obsidian", "💎 Тёмный обсидиан", 0.30),
        "ambush_chance": 35,
        "ambush_mob": {
            "name": "Каменный ползун", "hp": 65, "atk": 13, "armor": 5, "mdef": 1,
            "dmg_type": "physical", "weakness": ["ice", "nature"], "resist": ["fire"], "is_boss": False
        }
    },
    "cursed_woods": {
        "name": "🪓 Проклятый лес (Древесина)",
        "desc": "Мёртвая роща, чьи деревья впитали пепел и магию древних.",
        "common": ("cursed_wood", "🪵 Проклятая древесина", (2, 4)),
        "rare": ("ashen_oak_core", "🌳 Сердцевина пепельного дуба", 0.30),
        "ambush_chance": 35,
        "ambush_mob": {
            "name": "Лесной волколак", "hp": 60, "atk": 14, "armor": 2, "mdef": 3,
            "dmg_type": "physical", "weakness": ["fire", "holy"], "resist": ["shadow"], "is_boss": False
        }
    }
}

ALCHEMY_RECIPES = {
    "craft_minor_pot": {
        "result_code": "minor_heal_potion",
        "name": "🧪 Малое зелье крови (+45 HP)",
        "gold": 5,
        "materials": [("blood_moss", "🌿 Кровавый мох", 3)]
    },
    "craft_major_pot": {
        "result_code": "major_heal_potion",
        "name": "🍷 Большой эликсир крови (+110 HP)",
        "gold": 15,
        "materials": [("blood_moss", "🌿 Кровавый мох", 3), ("ashen_root", "🌱 Пепельный корень", 1)]
    }
}

CRAFT_GEAR_RECIPES = {
    "craft_obsidian_cleaver": {
        "result_code": "obsidian_cleaver",
        "name": "💀 Обсидиановый колун (Воин)",
        "gold": 80,
        "materials": [("iron_ore", "🪨 Железная руда", 5), ("dark_obsidian", "💎 Тёмный обсидиан", 2)]
    },
    "craft_ashen_longbow": {
        "result_code": "ashen_longbow",
        "name": "🔥 Лук пепельного дуба (Стрелок)",
        "gold": 80,
        "materials": [("cursed_wood", "🪵 Проклятая древесина", 5), ("ashen_oak_core", "🌳 Сердцевина дуба", 2)]
    },
    "craft_runic_staff": {
        "result_code": "runic_oak_staff",
        "name": "✨ Рунный посох Света (Маг)",
        "gold": 80,
        "materials": [("cursed_wood", "🪵 Проклятая древесина", 4), ("ashen_oak_core", "🌳 Сердцевина дуба", 2), ("ashen_root", "🌱 Пепельный корень", 1)]
    },
    "craft_heartwood_totem": {
        "result_code": "heartwood_totem",
        "name": "🌿 Тотем живого корня (Друид)",
        "gold": 80,
        "materials": [("cursed_wood", "🪵 Проклятая древесина", 4), ("ashen_oak_core", "🌳 Сердцевина дуба", 2), ("blood_moss", "🌿 Кровавый мох", 3)]
    },
    "craft_obsidian_hauberk": {
        "result_code": "obsidian_hauberk",
        "name": "🛡 Обсидиановая кольчуга (Все)",
        "gold": 75,
        "materials": [("iron_ore", "🪨 Железная руда", 6), ("dark_obsidian", "💎 Тёмный обсидиан", 2)]
    }
}
