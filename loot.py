from items import ITEMS
from random import choices
from dataclasses import dataclass
from typing import List
from random import randint



ITEMS_POOL = {
    "default": {"old_can": 1},
    "garbage": {"old_can": 1, "rusty_plate": 1, "metal_wire": 1},
    "food": {"stew_can": 2, "sprats_can": 2, "milk_can": 1, "crumbs": 2},
    "medical": {"small_medkit": 1},
    "equip_low_tier": {"cloth_bandage": 3, "sharp_knife": 1},
    "low_tier_foodshop": {"old_can": 7, "stew_can": 2, "sprats_can": 2, "milk_can": 1, "crumbs": 3},
    "grassfield": {"dry_sorrel": 5, "wormwood_root": 3, "dry_fiber": 7},
    "overgrown": {"sturdy_vine": 1}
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



def get_loot(loot_table: LootTable, receiver):
    """Выдаёт лут из таблицы"""

    if not loot_table or not loot_table.loot:
        return "ОШИБКА: Отсутствует LootTable или loot"
    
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
