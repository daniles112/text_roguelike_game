from entities import Entity
from actions import Attack, Defend, Run, OpenInventory, CombatAction
from gamemessage import *
from colors import *
from items.registry import ITEMS
from effects import Effect, Modifier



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
    


    def to_dict(self):
        """Превращает объект игрока в словарь для сохранения"""
        return {
            "name": self.name,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "base_damage": getattr(self, 'base_damage', 5),
            "armor": getattr(self, 'armor', 2),
            "inventory": self.inventory.to_dict(), 
            "equipment": self.equipment.to_dict(), 
            "effects": [effect.to_dict() for effect in self.effects],
            "armor_modifiers": [mod.to_dict() for mod in self.armor_modifiers],
            "dodge_chance": self.dodge_chance,
            "miss_chance": self.dodge_chance,
        }


    @classmethod
    def from_dict(cls, data, location):
        """Создаёт объект игрока из словаря"""
        player = cls(data["name"], location=location)
        
        player.hp = data.get("hp", player.max_hp)
        player.max_hp = data.get("max_hp", 100)
        player.base_damage = data.get("base_damage", 5)
        player.armor = data.get("armor", 2)
        player.dodge_chance = data.get("dodge_chance", 0)
        player.miss_chance = data.get("miss_chance", 0)

        player.inventory = Inventory.from_dict(data["inventory"])
        
        player.equipment = Equipment.from_dict(data["equipment"])

        player.effects = []
        if "effects" in data:
            for effect_data in data["effects"]:
                effect = Effect.from_dict(effect_data)
                if effect:
                    player.effects.append(effect)

        if "armor_modifiers" in data:
            for mod_data in data["armor_modifiers"]:
                modifier = Modifier.from_dict(mod_data)
                player.armor_modifiers.append(modifier)
        
        return player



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

    
    def add_item(self, item_key, quantity=1):
        result = []

        item_template = ITEMS.get(item_key)

        if isinstance(item_template, str):
            print(item_template)

            return [simple_wrap_in_gamemessage(f"ОШИБКА: {item_template} не существует.")]
        
        item_obj = item_template.create()
        
        for slot in self.slots:
            if slot.can_stack(item_obj):
                slot.quantity += quantity
                result.append(GameMessage(
                    RichText()
                    .add(f"Вы нашли:", color=LOOT)
                    .add(f"{item_obj} x{quantity}", color=calculate_item_color(item_obj))
                ))

                return result
            
        for slot in self.slots:
            if slot.is_empty:
                slot.item = item_obj
                slot.quantity = quantity
                result.append(GameMessage(
                    RichText()
                    .add(f"Вы нашли:", color=LOOT)
                    .add(f"{item_obj} x{quantity}", color=calculate_item_color(item_obj)), char_delay=SLOW_TEXT
                ))

                return result
            
        return [simple_wrap_in_gamemessage("Инвентарь полон. Освободите место, "
        "если хотите получать предметы.", color=SYSTEM)]
    

    def return_item(self, item):

        for slot in self.slots:
            if slot.is_empty:
                slot.item = item
                return
                
    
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
    

    def to_dict(self):
        """Превращает инвентарь в словарь для сохранения"""
        slots_data = []
        
        for slot in self.slots:
            if slot.item:
                slots_data.append({
                    "item_key": slot.item.key,
                    "quantity": slot.quantity
                })
            else:
                slots_data.append(None)

        return {
            "slots": slots_data,
            "size": self.size
        }


    @classmethod
    def from_dict(cls, data):
        """Создаёт инвентарь из словаря"""

        inventory = cls(size=data.get("size", 10))
        
        for i, slot_data in enumerate(data.get("slots", [])):
            if not slot_data or i >= len(inventory.slots):
                continue

            item_key = slot_data.get("item_key")
            quantity = slot_data.get("quantity", 1)

            if item_key:
                item_template = ITEMS.get(item_key)
                if item_template:
                    item = item_template.create()       
                    inventory.slots[i].item = item
                    inventory.slots[i].quantity = quantity
                else:
                    print(f"ОШИБКА: предмет '{item_key}' не найден в ITEMS")

        return inventory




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
        
        player.inventory.return_item(item)

        self.slots[slot] = None

        result.append(GameMessage(
                    RichText()
                    .add(f"Вы сняли:", color=SYSTEM)
                    .add(f"{item}", color=calculate_item_color(item))
                ))

        return result
    

    def to_dict(self):
        """Превращает экипировку в словарь для сохранения"""
        equipment_data = {}
        
        for slot_name, item in self.slots.items():
            if item:
                equipment_data[slot_name] = item.key
            else:
                equipment_data[slot_name] = None

        return {
            "equipment": equipment_data,
        }


    @classmethod
    def from_dict(cls, data):
        """Создаёт экипировку из словаря"""
        equipment = cls()
        
        for slot, item_key in data.get("equipment", {}).items():

            item_template = None

            if item_key:
                item_template = ITEMS.get(item_key)
                
            if item_template:
                item = item_template.create()
                equipment.slots[slot] = item

        return equipment
    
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





def create_player(name, location):
    return Player(name, location)