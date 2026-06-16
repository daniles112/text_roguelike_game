from items import ITEMS
from random import choices
from dataclasses import dataclass
from typing import List
from gamemessage import simple_wrap_in_gamemessage
from colors import MISS
from random import randint



ITEMS_POOL = {
    # Базовые / дефолтные пулы
    "default": {"old_can": 1, "ragged_cloth": 1, "rusty_plate": 1},

    "garbage": {
        "old_can": 3, 
        "rusty_plate": 3, 
        "metal_wire": 2, 
        "broken_alarm_clock": 2,
        "ragged_cloth": 2
    },

    # Еда и расходники
    "food": {
        "stew_can": 3, 
        "sprats_can": 3, 
        "milk_can": 2, 
        "crumbs": 3,
        "pickled_cucumbers": 3,
        "garlic_crackers": 3,
        "pickled_mushrooms": 2,
        "old_chocolate": 2,
        "honey_jar": 1,
        "wine_bottle": 1,
        "dry_sorrel": 2,
        "wormwood_root": 2,
        "fleshy_fruit": 2,
        "black_berry": 4
    },

    # Медицина и лечение
    "medical": {
        "small_medkit": 2,
    },

    # Локационные пулы
    "kitchen": {
        "kitchen_knife": 3,
        "cleaver": 2,
        "pickled_cucumbers": 4,
        "garlic_crackers": 5,
        "old_chocolate": 2,
        "glass_jar": 5,
        "gas_lighter": 1
    },

    "bedroom": {
        "rusty_scissors": 3,
        "ragged_cloth": 10,
        "old_chocolate": 1,
        "wine_bottle": 1,
        "cloth_bandage": 3,
        "broken_alarm_clock": 7,
    },

    "room": {
        "rusted_machete": 2,
        "spiked_bat": 1,
        "wine_bottle": 3,
        "broken_alarm_clock": 10,
        "glass_jar": 7
    },

    "basement": {
        "rusty_crowbar": 4,
        "old_hammer": 3,
        "pipe_wrench": 3,
        "gas_can": 1,
        "gas_lighter": 1,
        "rusted_machete": 3,
        "spiked_bat": 2
    },

    # Биомы / окружение
    "grassfield": {
        "dry_sorrel": 5, 
        "wormwood_root": 4, 
        "dry_fiber": 6,
    },

    "forest_hidden": {
        "cloth_bandage": 7,
        "small_medkit": 5,
        "gas_lighter": 1,
        "ragged_cloth": 3,
        "old_chocolate": 1
    },

    "overgrown": {
        "sturdy_vine": 4,
    },

}


@dataclass
class Loot:
    """Единица лута"""
    item_key: str
    weight: int = 1
    quantity: int = 1
    min_quantity: int = 1    


@dataclass
class LootTable:
    """Таблица лута"""
    loot: List[Loot]
    rolls: int = 1



def get_loot(loot_table: LootTable, receiver, chance=100):
    """Выдаёт лут из таблицы"""

    if not loot_table or not loot_table.loot:
        return "ОШИБКА: Отсутствует LootTable или loot"
    
    if randint(0, 100) > chance:
        return simple_wrap_in_gamemessage("Пусто.", color=MISS)
    
    items = loot_table.loot
    weights = [loot.weight for loot in items]

    chosen_loot = {}

    for _ in range(loot_table.rolls): # for roll in rolls
        chosen_item = choices(items, weights)[0]

        if chosen_item.min_quantity < chosen_item.quantity:
            quantity = randint(
                chosen_item.min_quantity,
                chosen_item.quantity)
        else:
            quantity = chosen_item.quantity

        item_key = chosen_item.item_key
        
        chosen_loot[item_key] = chosen_loot.get(item_key, 0) + quantity

    result = []

    for item_key, quantity in chosen_loot.items():
        item_obj = ITEMS.get(item_key)

        if item_obj is None:
            result.append(f"ОШИБКА: предмет {item_key} не найден.")

        result.append(receiver.inventory.add_item(item_obj, quantity))

    return result





def get_random_loot(item_pool, context):
    """Возвращает случайный предмет из выбранного пула"""
    items = []
    weights = []

    if item_pool not in ITEMS_POOL:
        return "Здесь нет ничего полезного..."

    pool = ITEMS_POOL[item_pool]

    items = list(pool.keys())
    weights = list(pool.values())

    chosen_key = choices(items, weights, k=1)[0]
    item = ITEMS[chosen_key]

    result = context["player"].inventory.add_item(item)

    return result



def choose_random_item(weighted_items: list, context):
    items = []
    weights = []

    for item, weight in weighted_items:
        items.append(item)
        weights.append(weight)

    choised_item_key = choices(items, weights)[0]

    item = ITEMS[choised_item_key]

    result = context["player"].inventory.add_item(item)

    return result
