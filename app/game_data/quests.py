QUESTS_CATALOG = {
    "clear_crypt_twice": {
        "name": "🕯 Зачистка катакомб",
        "desc": "Полностью зачистить «Заброшенный Склеп» 2 раза.",
        "goal_type": "clear_dungeon",
        "target": "abandoned_crypt",
        "required": 2,
        "reward_gold": 65,
        "reward_exp": 60,
        "reward_item": None
    },
    "slay_6_monsters": {
        "name": "💀 Охота на чудовищ",
        "desc": "Уничтожить любых 6 тварей в подземельях и засадах.",
        "goal_type": "kill_mob",
        "target": "any",
        "required": 6,
        "reward_gold": 45,
        "reward_exp": 40,
        "reward_item": "minor_heal_potion"
    },
    "kill_mordred": {
        "name": "👑 Голова Некроманта",
        "desc": "Одолеть босса Некроманта Мордреда в конце Склепа.",
        "goal_type": "kill_boss",
        "target": "abandoned_crypt",
        "required": 1,
        "reward_gold": 80,
        "reward_exp": 75,
        "reward_item": None
    },
    "gather_4_runs": {
        "name": "⛏ Запасы для гильдии",
        "desc": "Совершить 4 вылазки за травами, рудой или древесиной.",
        "goal_type": "gather_run",
        "target": "any",
        "required": 4,
        "reward_gold": 55,
        "reward_exp": 50,
        "reward_item": "minor_heal_potion"
    },
    "survive_3_ambushes": {
        "name": "🌲 Зачистка окрестных трактов",
        "desc": "Отбить 3 засады диких тварей во время сбора ресурсов.",
        "goal_type": "gather_ambush",
        "target": "any",
        "required": 3,
        "reward_gold": 90,
        "reward_exp": 85,
        "reward_item": "major_heal_potion"
    },
    "clear_ashen_rift": {
        "name": "🔥 Усмирение Разлома (3+ ур.)",
        "desc": "Зачистить «Пепельный Разлом» и сразить Повелителя Инферналов Игниса.",
        "goal_type": "clear_dungeon",
        "target": "ashen_rift",
        "required": 1,
        "reward_gold": 140,
        "reward_exp": 130,
        "reward_item": "minor_heal_potion"
    },
    "slay_sindragor": {
        "name": "❄️ Погибель Дракона (5+ ур.)",
        "desc": "Одолеть Ледяного Дракона Синдрагора в Цитадели Вечной Стужи.",
        "goal_type": "kill_boss",
        "target": "frost_citadel",
        "required": 1,
        "reward_gold": 300,
        "reward_exp": 260,
        "reward_item": "major_heal_potion"
    },
    "slay_malakor": {
        "name": "👑 Свержение Пепельного Короля (7+ ур.)",
        "desc": "Сокрушить Пепельного Короля Малакора в Тронном Зале.",
        "goal_type": "kill_boss",
        "target": "ashen_throne",
        "required": 1,
        "reward_gold": 550,
        "reward_exp": 450,
        "reward_item": "major_heal_potion"
    }
}
