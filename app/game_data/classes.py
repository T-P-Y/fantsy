CLASSES_DATA = {
    "warrior": {
        "name": "⚔️ Воин",
        "desc": "Закалённый в боях боец передовой линии.",
        "subclasses": {
            "warrior_guardian": {
                "name": "🛡 Страж",
                "desc": "Непробиваемый бастион с мечом и щитом. Высокая физ. броня и запас здоровья.",
                "hp": 140, "atk": 12, "armor": 8, "mdef": 3, "crit": 5, "dmg_type": "physical",
                "starter_items": ["rusted_sword_shield", "tattered_gambeson"]
            },
            "warrior_berserker": {
                "name": "🪓 Берсерк",
                "desc": "Яростный рубака с двумя двуручниками. Огромный урон ценой слабой защиты.",
                "hp": 115, "atk": 20, "armor": 2, "mdef": 2, "crit": 12, "dmg_type": "physical",
                "starter_items": ["twin_cleavers", "tattered_gambeson"]
            }
        }
    },
    "ranger": {
        "name": "🏹 Стрелок",
        "desc": "Охотник теней, поражающий врагов на расстоянии.",
        "subclasses": {
            "ranger_sniper": {
                "name": "🎯 Снайпер",
                "desc": "Мастер тяжёлого арбалета. Смертоносные критические выстрелы.",
                "hp": 95, "atk": 18, "armor": 3, "mdef": 4, "crit": 25, "dmg_type": "physical",
                "starter_items": ["cracked_crossbow", "worn_leather_tunic"]
            },
            "ranger_beastmaster": {
                "name": "🐺 Вожак стаи",
                "desc": "Следопыт с луком и верным лютоволком, атакующим врага каждый ход.",
                "hp": 105, "atk": 15, "armor": 4, "mdef": 4, "crit": 10, "dmg_type": "physical",
                "starter_items": ["hunting_bow", "worn_leather_tunic"]
            }
        }
    },
    "mage": {
        "name": "🔮 Волшебник",
        "desc": "Повелитель запретной стихийной магии.",
        "subclasses": {
            "mage_fire": {
                "name": "🔥 Пиромант",
                "desc": "Испепеляет врагов огнём и накладывает эффект горения.",
                "hp": 85, "atk": 22, "armor": 1, "mdef": 7, "crit": 15, "dmg_type": "fire",
                "starter_items": ["charred_staff", "apprentice_robe"]
            },
            "mage_ice": {
                "name": "❄️ Криомант",
                "desc": "Сковывает противников льдом, снижая их урон.",
                "hp": 90, "atk": 17, "armor": 3, "mdef": 8, "crit": 10, "dmg_type": "ice",
                "starter_items": ["frost_wand", "apprentice_robe"]
            }
        }
    },
    "druid": {
        "name": "🌿 Друид",
        "desc": "Хранитель древних рощ, принимающий звериный облик.",
        "subclasses": {
            "druid_bear": {
                "name": "🐻 Облик Медведя",
                "desc": "Свирепый зверь с колоссальным здоровьем и регенерацией в бою.",
                "hp": 150, "atk": 11, "armor": 7, "mdef": 6, "crit": 5, "dmg_type": "nature",
                "starter_items": ["oak_totem", "moss_cloak"]
            },
            "druid_cat": {
                "name": "🐆 Облик Кота",
                "desc": "Стремительный хищник с высокими критами и шансом уклонения.",
                "hp": 95, "atk": 19, "armor": 2, "mdef": 5, "crit": 22, "dmg_type": "physical",
                "starter_items": ["fang_claw", "moss_cloak"]
            }
        }
    }
}

STARTER_ITEMS_CATALOG = [
    {"code": "rusted_sword_shield", "name": "Ржавый меч и башенный щит", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 10, "bonus_atk": 3, "bonus_armor": 3, "bonus_mdef": 1, "price": 20},
    {"code": "twin_cleavers", "name": "Парные зазубренные секиры", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 0, "bonus_atk": 6, "bonus_armor": 0, "bonus_mdef": 0, "price": 20},
    {"code": "cracked_crossbow", "name": "Треснувший арбалет", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 0, "bonus_atk": 6, "bonus_armor": 0, "bonus_mdef": 0, "price": 20},
    {"code": "hunting_bow", "name": "Охотничий тисовый лук", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 5, "bonus_atk": 4, "bonus_armor": 1, "bonus_mdef": 1, "price": 20},
    {"code": "charred_staff", "name": "Обугленный посох пепла", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 0, "bonus_atk": 7, "bonus_armor": 0, "bonus_mdef": 2, "price": 20},
    {"code": "frost_wand", "name": "Жезл вечной мерзлоты", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 5, "bonus_atk": 5, "bonus_armor": 1, "bonus_mdef": 3, "price": 20},
    {"code": "oak_totem", "name": "Тотем древнего дуба", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 15, "bonus_atk": 2, "bonus_armor": 2, "bonus_mdef": 3, "price": 20},
    {"code": "fang_claw", "name": "Костяные когти рыси", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 0, "bonus_atk": 6, "bonus_armor": 0, "bonus_mdef": 1, "price": 20},
    {"code": "tattered_gambeson", "name": "Потрёпанный стёганый гамбезон", "slot": "armor", "allowed_class": "warrior", "bonus_hp": 15, "bonus_atk": 0, "bonus_armor": 2, "bonus_mdef": 0, "price": 15},
    {"code": "worn_leather_tunic", "name": "Поношенная кожаная куртка", "slot": "armor", "allowed_class": "ranger", "bonus_hp": 10, "bonus_atk": 1, "bonus_armor": 2, "bonus_mdef": 1, "price": 15},
    {"code": "apprentice_robe", "name": "Рваная мантия послушника", "slot": "armor", "allowed_class": "mage", "bonus_hp": 5, "bonus_atk": 2, "bonus_armor": 1, "bonus_mdef": 3, "price": 15},
    {"code": "moss_cloak", "name": "Плащ из болотного мха и шкур", "slot": "armor", "allowed_class": "druid", "bonus_hp": 15, "bonus_atk": 0, "bonus_armor": 2, "bonus_mdef": 2, "price": 15},
]
