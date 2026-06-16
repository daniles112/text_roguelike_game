from entities import Entity
from actions import Attack, Defend, Run, OpenInventory, CombatAction
from gamemessage import *
from colors import *
#from utils import wrap_text_in_frame



class Player(Entity):
    def __init__(self, name, location):
        super().__init__(name, type="Человек", max_hp=100, armor=2, base_damage=5)
        self.inventory = Inventory(size=10)
        self.equipment = Equipment()
        self.location = location
        self.available_actions = {"атака": Attack(),
                                  "защита": Defend(),
                                  "бежать": Run(), 
                                  "инвентарь": OpenInventory()}
        self.in_fight = False
        self.skip_turn = False


    def act(self, action, target):
        action.execute(self, target)


    def get_damage(self):
        bonus = self.equipment.get_total_stats()["damage"]
        return self.base_damage + bonus
    

    def get_armor(self):
        addict_armor = self.equipment.get_total_stats()["armor"]

        return self.armor + addict_armor
    
    
    def get_weapon(self):
        if self.equipment.slots["weapon"]:
            return self.equipment.slots["weapon"]
        else:
            return None
        
        
    def has_item(self, item_key, count=1):

        if self.get_weapon().name == item_key:
            return True

        for slot in self.inventory.slots:
            if slot.item and slot.item.name == item_key:
                if slot.quantity < count:
                    continue
                else:
                    return True
        return False



    def take_turn(self, action_key, context):

        action = self.available_actions.get(action_key)

        if not action:
            return "Неверное действие", False

        if not self.in_fight:
            return "Вы не в бою.", False
        
        if isinstance(action, CombatAction):
            return action, action.consumes_turn

        output = action.execute(self, context.get("enemy"), context)

        if isinstance(output, list):
            return output, action.consumes_turn

        return [output], action.consumes_turn


class InventorySlot:
    def __init__(self, index, item=None, quantity=0):
        self.item = item
        self.quantity = quantity
        self.index = index

    @property
    def is_empty(self):
        return self.item is None
    
    def can_stack(self, item):
        return (
            not self.is_empty
            and self.item.name == item.name
            and self.item.stackable
        )
    

class Inventory:
    def __init__(self, size=10):
        self.size = size
        self.slots = [InventorySlot(index=i) for i in range(size)]

    
    def add_item(self, item, quantity=1):
        result = []
        
        for slot in self.slots:
            if slot.can_stack(item):
                slot.quantity += quantity
                result.append(GameMessage(
                    RichText()
                    .add(f"Вы нашли:", color=LOOT)
                    .add(f"{item} x{quantity}", color=calculate_item_color(item))
                ))

                return result
            
        for slot in self.slots:
            if slot.is_empty:
                slot.item = item
                slot.quantity = quantity
                result.append(GameMessage(
                    RichText()
                    .add(f"Вы нашли:", color=LOOT)
                    .add(f"{item} x{quantity}", color=calculate_item_color(item)), char_delay=SLOW_TEXT
                ))

                return result
            
        return [simple_wrap_in_gamemessage("Инвентарь полон. Освободите место, "
        "если хотите получать предметы.", color=SYSTEM)]
    
    
    def remove_item(self, item, all=False):
        result = []

        for slot in self.slots:

            if slot.item and slot.item.name == item:
                result.append(GameMessage(
                    RichText()
                    .add(f"Вы выбросили:", color=SYSTEM)
                    .add(f"{item} x{slot.quantity}", color=calculate_item_color(slot.item))
                ))


                if all:
                    slot.quantity = 0
                    slot.item = None
                elif slot.quantity > 1:
                    slot.quantity -= 1
                else:
                    slot.quantity = 0
                    slot.item = None

                return result

        return simple_wrap_in_gamemessage("Вы не можете это выбросить.", color=WARNING)
    
    
    def get_item_by_name(self, name):
        for slot in self.slots:
            if slot.item and slot.item.name.lower() == name.lower():
                return slot.item
        
        return None

    # ИСПОЛЬЗУЕТСЯ В КОНСОЛЬНОЙ ВЕРСИИ
    """
    def display(self, player):
        result = []

        result.append("───────────────────────")
        result.append(f"  ЗДОРОВЬЕ: {player.print_hp()}")
        result.append("───────────────────────")

        for slot in self.slots:
            if slot.is_empty:
                result.append(wrap_text_in_frame(text="─── ПУСТО ───", color="black"))

            else:
                item = slot.item
                result.append(item.wrap_in_frame(quantity=slot.quantity))

        return simple_wrap_in_gamemessage("\n".join(result))
    """
    

class Equipment:
    def __init__(self):
        self.slots = {
            "weapon": None,
            "body": None,
            "helmet": None,
        }


    def get_total_stats(self):
        total = {"damage": 0, "armor": 0}

        for item in self.slots.values():
            if item:
                for k, v in item.stats.items():
                    total[k] += v

        return total
    

    def equip(self, item, player):
        result = []

        if not item:
            return "Ошибка экипировки. Передано None"
        
        slot = item.slot
        old_item = self.slots.get(slot)

        if old_item:
            player.inventory.add_item(old_item)

        self.slots[slot] = item
        player.inventory.remove_item(item.name, all=True)

        result.append(GameMessage(
                    RichText()
                    .add(f"Вы экипировали:", color=SYSTEM)
                    .add(f"{item}", color=calculate_item_color(item))
                ))

        return result
    

    def unequip(self, slot, player):
        result = []

        item = self.slots.get(slot)

        if not item:
            return simple_wrap_in_gamemessage(f"В слоте {slot} ничего не экипировано.")
        
        add_result = player.inventory.add_item(item)

        # add_result теперь всегда список
        if len(add_result) > 0 and "полон" in str(add_result[0]):
            return simple_wrap_in_gamemessage("Инвентарь полон. Освободите место.", color=SYSTEM)
        
        self.slots[slot] = None

        result.append(GameMessage(
                    RichText()
                    .add(f"Вы сняли:", color=SYSTEM)
                    .add(f"{item}", color=calculate_item_color(item))
                ))

        return result
    

    # ИСПОЛЬЗУЕТСЯ В КОНСОЛЬНОЙ ВЕРСИИ
    """
    def display(self, player):
        result = []
        slot_names = {
            "weapon": "ОРУЖИЕ",
            "body": "ОДЕЖДА",
            "helmet": "ГОЛОВА"
        }

        for key, name in slot_names.items():
            item = self.slots.get(key)
            if item:
                item = item.wrap_in_frame()
            else:
                item = wrap_text_in_frame(text="─── СВОБОДНО ───", lenght=20)
            result.append(f"   {name}:\n{item}")
       
        result.append("   СТАТЫ: \n───────────────")
        result.append(f"  • Урон: {player.get_damage()}")
        result.append(f"  • Защита: {player.get_armor()}")

        return simple_wrap_in_gamemessage("\n".join(result))

    """
    
# ВАЖНОЕ ЗАМЕЧЕНИЕ. Если сравнивать для идентичных объекта, результатом сравнения не всегда будет
# True из-за того, что мы сравниваем ссылки на эти объекты, а ССЫЛКИ уже могут быть разными.
# Даже если это полная копия этого объекта.

# Для того, чтобы определить идентичность этих объектов, нужно использовать оператор -- is --
    def get_slot_by_item(self, item):
        if not item:
            print("ОШИБКА: НЕСООТВЕТСТВИЕ ЗНАЧЕНИЯ. ПЕРЕДАНО: None")
            return None
    
        for slot, equipped_item in self.slots.items():
            # ТУТ проверка на идентичность - *is* (один и тот же объект в памяти)
            if equipped_item is item:
                return slot
            
            # А ТУТ проверка на одинаковые ссылки (==) на случай дубликатов
            if equipped_item and equipped_item.name == item.name:
                return slot
            
        print(f"СЛОТ НЕ НАЙДЕН. obj:{item}")
        return None
