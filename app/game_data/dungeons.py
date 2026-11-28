ELEMENT_LABELS = {
    "none": "Нет",
    "physical": "⚔️ Физ.",
    "fire": "🔥 Огонь",
    "ice": "❄️ Лёд",
    "nature": "🌿 Природа",
    "shadow": "💀 Тьма",
    "holy": "✨ Свет"
}

SUBCLASS_SKILLS = {
    "warrior_guardian": {
        "name": "🛡 Удар щитом",
        "elem": "physical",
        "desc": "Оглушает врага (пропускает ход) и наносит 110% физ. урона."
    },
    "warrior_berserker": {
        "name": "🪓 Кровавая жатва",
        "elem": "physical",
        "desc": "Сокрушительный удар двумя секирами на 180% физ. урона."
    },
    "ranger_sniper": {
        "name": "🎯 Выстрел в сердце",
        "elem": "physical",
        "desc": "Игнорирует физ. броню врага и наносит 170% урона."
    },
    "ranger_beastmaster": {
        "name": "🐺 Команда: Взять!",
        "elem": "physical",
        "desc": "Вы и ваш лютоволк атакуете вместе (160% физ. урона)."
    },
    "mage_fire": {
        "name": "🔥 Огненный шар",
        "elem": "fire",
        "desc": "Взрыв пламени: 150% урона огнём + поджог на 2 хода."
    },
    "mage_ice": {
        "name": "❄️ Ледяные оковы",
        "elem": "ice",
        "desc": "130% урона льдом и заморозка (враг бьёт в 2 раза слабее 2 хода)."
    },
    "druid_bear": {
        "name": "🐻 Рёв и регенерация",
        "elem": "nature",
        "desc": "Восстанавливает 25% от макс. HP и бьёт силой природы (100% урона)."
    },
    "druid_cat": {
        "name": "🐆 Смертельный выпад",
        "elem": "physical",
        "desc": "Молниеносный укус на 165% урона с удвоенным шансом крита."
    }
}

DUNGEON_LOOT_CATALOG = [
    # Тир 1-2 (Заброшенный Склеп)
    {"code": "crypt_ring", "name": "Костяное кольцо могильщика", "slot": "accessory", "allowed_class": "all", "bonus_hp": 15, "bonus_atk": 2, "bonus_armor": 1, "bonus_mdef": 2, "elem_type": "shadow", "elem_dmg": 2, "price": 50},
    {"code": "frost_broadsword", "name": "❄️ Ледяной рунический бастард", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 10, "bonus_atk": 7, "bonus_armor": 2, "bonus_mdef": 1, "elem_type": "ice", "elem_dmg": 5, "price": 75},
    {"code": "shadow_longbow", "name": "💀 Длинный лук сумрака", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 5, "bonus_atk": 8, "bonus_armor": 0, "bonus_mdef": 2, "elem_type": "shadow", "elem_dmg": 4, "price": 75},
    {"code": "cultist_staff", "name": "🔥 Посох пепельного культа", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 10, "bonus_atk": 9, "bonus_armor": 0, "bonus_mdef": 3, "elem_type": "fire", "elem_dmg": 5, "price": 75},
    {"code": "elder_totem", "name": "🌿 Тотем древнего духа", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 25, "bonus_atk": 5, "bonus_armor": 3, "bonus_mdef": 4, "elem_type": "nature", "elem_dmg": 4, "price": 75},
    {"code": "rotten_bone", "name": "Проклятая кость (трофей)", "slot": "junk", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 15},

    # Тир 3 (Пепельный Разлом, 3+ ур.)
    {"code": "infernal_heart", "name": "🔥 Сердце инфернала (трофей)", "slot": "junk", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 45},
    {"code": "ember_plate", "name": "🔥 Латы вулканического шлака", "slot": "armor", "allowed_class": "warrior", "bonus_hp": 55, "bonus_atk": 3, "bonus_armor": 9, "bonus_mdef": 6, "elem_type": "none", "elem_dmg": 0, "price": 160},
    {"code": "cinder_bow", "name": "🔥 Самострел Игниса", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 15, "bonus_atk": 13, "bonus_armor": 2, "bonus_mdef": 4, "elem_type": "fire", "elem_dmg": 8, "price": 170},
    {"code": "glacier_scepter", "name": "❄️ Скипетр вечного хлада", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 20, "bonus_atk": 14, "bonus_armor": 2, "bonus_mdef": 7, "elem_type": "ice", "elem_dmg": 9, "price": 170},
    {"code": "ashwood_mantle", "name": "🌿 Мантия пепельной рощи", "slot": "armor", "allowed_class": "druid", "bonus_hp": 60, "bonus_atk": 4, "bonus_armor": 7, "bonus_mdef": 8, "elem_type": "none", "elem_dmg": 0, "price": 160},

    # Тир 4 / Легендарный (Цитадель Вечной Стужи, 5+ ур.)
    {"code": "dragon_scale", "name": "❄️ Чешуя ледяного дракона (трофей)", "slot": "junk", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 90},
    {"code": "frostmourne", "name": "❄️ Ледяная Скорбь (Frostmourne)", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 40, "bonus_atk": 20, "bonus_armor": 5, "bonus_mdef": 5, "elem_type": "ice", "elem_dmg": 14, "price": 320},
    {"code": "sunfire_bow", "name": "✨ Лук Солнечного Затмения", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 25, "bonus_atk": 21, "bonus_armor": 3, "bonus_mdef": 6, "elem_type": "holy", "elem_dmg": 13, "price": 320},
    {"code": "phoenix_staff", "name": "🔥 Посох Пепельного Феникса", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 30, "bonus_atk": 23, "bonus_armor": 3, "bonus_mdef": 10, "elem_type": "fire", "elem_dmg": 15, "price": 320},
    {"code": "worldtree_totem", "name": "🌿 Реликвия Мирового Древа", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 70, "bonus_atk": 16, "bonus_armor": 8, "bonus_mdef": 10, "elem_type": "nature", "elem_dmg": 12, "price": 320},
    {"code": "sindragor_crown", "name": "👑 Печать Синдрагора", "slot": "accessory", "allowed_class": "all", "bonus_hp": 50, "bonus_atk": 6, "bonus_armor": 5, "bonus_mdef": 7, "elem_type": "ice", "elem_dmg": 6, "price": 280},
]

DUNGEONS = {
    "abandoned_crypt": {
        "name": "🕯 Заброшенный Склеп",
        "min_level": 1,
        "desc": "Сырые катакомбы, где оживают мертвецы. Нежить боится огня и света. (3 комнаты)",
        "rooms": [
            {"name": "Гниющий упырь", "hp": 45, "atk": 9, "armor": 1, "mdef": 0, "dmg_type": "physical", "weakness": ["fire", "holy"], "resist": ["shadow", "nature"], "is_boss": False},
            {"name": "Скелет-стражник", "hp": 60, "atk": 12, "armor": 3, "mdef": 1, "dmg_type": "physical", "weakness": ["fire", "holy"], "resist": ["shadow", "ice"], "is_boss": False},
            {"name": "👑 Некромант Мордред", "hp": 95, "atk": 16, "armor": 1, "mdef": 5, "dmg_type": "shadow", "weakness": ["fire", "holy"], "resist": ["shadow"], "is_boss": True},
        ],
        "gold_reward": (25, 45),
        "exp_reward": 45,
        "loot_pool": ["rotten_bone", "crypt_ring", "frost_broadsword", "shadow_longbow", "cultist_staff", "elder_totem"]
    },
    "ashen_rift": {
        "name": "🔥 Пепельный Разлом",
        "min_level": 3,
        "desc": "Пылающая трещина в земной тверди. Порождения пламени уязвимы ко льду. (3 комнаты)",
        "rooms": [
            {"name": "Пепельный бес", "hp": 95, "atk": 18, "armor": 3, "mdef": 5, "dmg_type": "fire", "weakness": ["ice"], "resist": ["fire", "nature"], "is_boss": False},
            {"name": "Магмовый голем", "hp": 135, "atk": 22, "armor": 8, "mdef": 4, "dmg_type": "physical", "weakness": ["ice"], "resist": ["fire", "physical"], "is_boss": False},
            {"name": "👑 Повелитель Инферналов Игнис", "hp": 195, "atk": 28, "armor": 6, "mdef": 9, "dmg_type": "fire", "weakness": ["ice"], "resist": ["fire", "shadow"], "is_boss": True},
        ],
        "gold_reward": (65, 105),
        "exp_reward": 95,
        "loot_pool": ["infernal_heart", "ember_plate", "cinder_bow", "glacier_scepter", "ashwood_mantle"]
    },
    "frost_citadel": {
        "name": "❄️ Цитадель Вечной Стужи",
        "min_level": 5,
        "desc": "Ледяной бастион проклятого дракона. Боится огня и священного света. (3 комнаты)",
        "rooms": [
            {"name": "Ледяной банши", "hp": 155, "atk": 26, "armor": 4, "mdef": 10, "dmg_type": "ice", "weakness": ["fire", "holy"], "resist": ["ice", "shadow"], "is_boss": False},
            {"name": "Рыцарь Ледяной Смерти", "hp": 210, "atk": 32, "armor": 12, "mdef": 8, "dmg_type": "physical", "weakness": ["fire", "holy"], "resist": ["ice"], "is_boss": False},
            {"name": "👑 Ледяной Дракон Синдрагор", "hp": 310, "atk": 38, "armor": 10, "mdef": 14, "dmg_type": "ice", "weakness": ["fire", "holy"], "resist": ["ice", "nature"], "is_boss": True},
        ],
        "gold_reward": (130, 200),
        "exp_reward": 170,
        "loot_pool": ["dragon_scale", "frostmourne", "sunfire_bow", "phoenix_staff", "worldtree_totem", "sindragor_crown"]
    }
}

# Тир 5 (Тронный Зал Пепельного Короля, 7+ ур.)
DUNGEON_LOOT_CATALOG.extend([
    {"code": "ashen_crown_trophy", "name": "👑 Осколок Пепельной Короны (трофей)", "slot": "junk", "allowed_class": "all", "bonus_hp": 0, "bonus_atk": 0, "bonus_armor": 0, "bonus_mdef": 0, "elem_type": "none", "elem_dmg": 0, "price": 160},
    {"code": "incinerator_blade", "name": "🔥 Клинок Испепелителя", "slot": "weapon", "allowed_class": "warrior", "bonus_hp": 60, "bonus_atk": 28, "bonus_armor": 7, "bonus_mdef": 7, "elem_type": "fire", "elem_dmg": 18, "price": 500},
    {"code": "skyrender_bow", "name": "✨ Лук Небесного Раскола", "slot": "weapon", "allowed_class": "ranger", "bonus_hp": 40, "bonus_atk": 30, "bonus_armor": 4, "bonus_mdef": 8, "elem_type": "holy", "elem_dmg": 18, "price": 500},
    {"code": "abyssal_scepter", "name": "💀 Скипетр Первородной Бездны", "slot": "weapon", "allowed_class": "mage", "bonus_hp": 45, "bonus_atk": 32, "bonus_armor": 4, "bonus_mdef": 14, "elem_type": "shadow", "elem_dmg": 20, "price": 500},
    {"code": "primordial_heart", "name": "🌿 Сердце Первородного Леса", "slot": "weapon", "allowed_class": "druid", "bonus_hp": 100, "bonus_atk": 23, "bonus_armor": 10, "bonus_mdef": 13, "elem_type": "nature", "elem_dmg": 17, "price": 500},
    {"code": "malakor_signet", "name": "👑 Венец Пепельного Короля", "slot": "accessory", "allowed_class": "all", "bonus_hp": 75, "bonus_atk": 10, "bonus_armor": 7, "bonus_mdef": 9, "elem_type": "holy", "elem_dmg": 9, "price": 450},
])

DUNGEONS["ashen_throne"] = {
    "name": "👑 Тронный Зал Пепельного Короля",
    "min_level": 7,
    "desc": "Сердце павшей столицы, где восседает бессмертный владыка Скверны. Боится света и льда. (3 комнаты)",
    "rooms": [
        {"name": "Пепельный Страж Трона", "hp": 250, "atk": 36, "armor": 14, "mdef": 10, "dmg_type": "physical", "weakness": ["ice", "holy"], "resist": ["fire"], "is_boss": False},
        {"name": "Архимаг Скверны Вейн", "hp": 310, "atk": 44, "armor": 8, "mdef": 18, "dmg_type": "shadow", "weakness": ["holy"], "resist": ["shadow", "fire"], "is_boss": False},
        {"name": "👑 Пепельный Король Малакор", "hp": 460, "atk": 52, "armor": 14, "mdef": 18, "dmg_type": "fire", "weakness": ["ice", "holy"], "resist": ["fire", "shadow"], "is_boss": True},
    ],
    "gold_reward": (240, 360),
    "exp_reward": 300,
    "loot_pool": ["ashen_crown_trophy", "incinerator_blade", "skyrender_bow", "abyssal_scepter", "primordial_heart", "malakor_signet"]
}
