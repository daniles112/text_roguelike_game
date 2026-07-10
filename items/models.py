from random import randint
from gamemessage import *
from colors import *







class Item:
    def __init__(self, name, types, description, cost, rarity, use_effect=None, is_consumable=False, stackable=True):
        self.name = name
        self.key = None
        self.types = types
        self.description = description
        self.cost = cost
        self.rarity = rarity
        self.use_effect = use_effect  # функция
        self.is_consumable = is_consumable
        self.stackable = stackable

        from GUI import get_font_size, ITEM_INVENTORY_RECT

        self.display_font_size = get_font_size(self.name, ITEM_INVENTORY_RECT.width)

    def use(self, actor):
        if not self.use_effect:
            return "Этот предмет нельзя использовать."
        return self.use_effect(actor)
    

    def __str__(self):
        return self.name
    



class HealItem(Item):
    def __init__(self,
                name,
                description, 
                cost, 
                rarity, 
                heal_amount=0, 
                is_unknown=False,
                clear_effects=None, 
                buffs=None, 
                types="Расходник"):
        
        super().__init__(name=name, 
                         types=types, 
                         description=description, 
                         cost=cost, 
                         rarity=rarity, 
                         use_effect=self.heal, 
                         is_consumable=True, 
                         stackable=True)
        
        self.clear_effects = clear_effects or []
        self.buffs = buffs or []

        if isinstance(heal_amount, tuple):
            self.heal_amount = heal_amount
        else:   
            self.heal_amount = heal_amount

        self.is_unknown = is_unknown


    def heal(self, actor):
        result = []

        if self.heal_amount:

            if isinstance(self.heal_amount, tuple):
                heal = randint(self.heal_amount[0], self.heal_amount[1])
            else:
                heal = self.heal_amount

            actor.hp = min(actor.max_hp, actor.hp + heal)
            result.append(GameMessage(
                RichText()
                .add(actor.name)
                .add("восстановил")
                .add(f"{heal} ОЗ", color=REGEN)
            ))

        if self.clear_effects:
            for cl_eff in self.clear_effects:
                if isinstance(cl_eff, str):
                    text = self.clear_effect(actor, cl_eff, amount=None)
                else:
                    eff_name, amount = cl_eff
                    text = self.clear_effect(actor, eff_name, amount=amount)
                
                if text:
                    result.append(text)

        if self.buffs:
            text = self.apply_buffs(actor)

            if text:
                result.append(text)

        return result
    

    def clear_effect(self, actor, effect_name, amount):
        for effect in actor.effects[:]: # копия списка для безопасного удаления

            if effect_name == effect.name:

                if amount is None or amount >= effect.duration:
                    effect.duration = 0
                    effect.on_remove(actor)
                    actor.effects.remove(effect)

                    return f"{actor.name} избавился от эффекта '{effect_name}'."
                
                else:
                    effect.duration -= amount
                    effect.update()

                    return f"{actor.name} ослабил {effect_name}."
                
        return ""
    

    def apply_buffs(self, actor):
        result = []
        for buff in self.buffs:
            text = buff.try_apply(actor, actor)

            if text:
                result.append(text)
        
        return result
    





class EquipItem(Item):
    def __init__(self, name, description, cost, rarity, slot, stats, effects=None, types="Снаряжение"):
        super().__init__(name, types, description, cost, rarity, is_consumable=False, stackable=False)
        self.slot = slot
        self.stats = stats or {}
        self.effects = effects or []




class Weapon(EquipItem):
    def __init__(self, 
                 name, 
                 description, 
                 cost, 
                 rarity, 
                 damage,
                 armor_pen=0,
                 crit_chance=0,
                 effects=None):
        
        super().__init__(
            name = name, 
            description = description,
            cost = cost,
            rarity = rarity,
            slot = "weapon",
            stats = {"damage": damage},
            effects = effects,
            types = "Оружие")
        
        self.damage=damage
        self.armor_pen = armor_pen
        self.crit_chance = crit_chance
        self.effects = effects or []





class ItemTemplate:
    
    def __init__(self, cls, **kwargs):
        self.cls = cls
        self.kwargs = kwargs
        self.key = None

    def create(self):
        obj = self.cls(**self.kwargs)
        obj.key = self.key
        return obj