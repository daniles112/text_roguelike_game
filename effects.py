from abc import ABC, abstractmethod
from gamemessage import GameMessage, RichText
from random import randint
from colors import *


EFFECT_REGISTRY = {}

def register_effect(cls):
    EFFECT_REGISTRY[cls.__name__] = cls
    return cls



class Modifier:
    def __init__(self, value, source=None):
        self.value = value
        self.source = source


    def to_dict(self):
        """Сохраняем модификатор"""
        return {
            "value": getattr(self, 'value', 0),
            "source": getattr(self, 'source', None),
        }


    @classmethod
    def from_dict(cls, data):
        """Восстанавливаем модификатор"""

        modifier = cls(
            value=data.get("value", 0),
            source=data.get("source", None),
        )
        return modifier




class Effect(ABC):
    def __init__(self, name, duration, power=0, stackable=True):
        self.name = name
        self.duration = duration
        self.power = power
        self.stackable = stackable

    def modify_incoming_damage(self, damage):
        return damage


    def on_turn_end(self, target):
        self.duration -= 1
        return ""
    
    
    def on_apply(self, actor, target):
        return ""


    def on_turn_start(self, target):
        pass


    def on_remove(self, target):
        pass


    def stack(self, duration):
        self.duration += duration


    def update(self):
        pass


    @property
    def expired(self):
        return self.duration <= 0


    def to_dict(self):
        """Сохраняем эффект"""
        return {
            "class_name": self.__class__.__name__,  
            "duration": getattr(self, 'duration', 0),
            "power": getattr(self, 'power', 0),
        }


    @classmethod
    def from_dict(cls, data):
        """Восстанавливаем эффект"""

        class_name = data.get("class_name")
        effect_cls = EFFECT_REGISTRY.get(class_name)

        effect = effect_cls(
            duration=data.get("duration", 0),
            power=data.get("power", 0),
        )
        return effect
    

    


class StatusEffect(Effect):
    def __init__(self, name, duration, power=0):
        super().__init__(name, duration, power)
        self.name = name
        self.duration = duration
        self.power = power


@register_effect
class PoisonEffect(StatusEffect):
    def __init__(self, duration, name="Отравление"):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration


    def on_apply(self, actor, target):
        text = GameMessage(
            (RichText()
             .add(target.name, color=POISON)
             .add("отравлен.", color=POISON)
             ), delay=100
        )

        return text

    
    def on_turn_start(self, target):

        result = []

        damage = int(target.max_hp * 0.05)
        target.hp -= damage

        result.append(GameMessage(
            (RichText()
            .add(target.name)
            .add("теряет")
            .add(f"{damage} ОЗ", color="red")
            .add("из-за отравления.")
            ), delay=100
        ))

        return result
    


@register_effect
class BleedEffect(StatusEffect):
    def __init__(self, duration, name="Кровотечение"):
        super().__init__(name, duration, power=1)
        self.name = name
        self.duration = duration


    def on_apply(self, actor, target):
        if not has_effect(target, self.name):
            self.power = int(max(1, actor.base_damage*0.2))

        text = GameMessage(
            (RichText()
             .add(target.name, color=BLEED)
             .add("истекает кровью.", color=BLEED)
             ), delay=100
        )

        return text
    

    def on_turn_end(self, target): 
        result = []

        damage = self.power * self.duration
        target.hp -= damage

        result.append(GameMessage(
            (RichText()
            .add(target.name)
            .add("теряет")
            .add(f"{damage} ОЗ", color="red")
            .add("из-за кровотечения.")
            ), delay=100
        ))

        self.duration -= 1  

        return result


    

@register_effect
class CorrosionEffect(StatusEffect):
    def __init__(self, duration, name="Коррозия", power=6):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration
        self.power = power

    
    def on_apply(self, actor, target):

        effect = has_effect(target, self.name)

        if effect:
            effect.update_modifier()
            
        else:    
            reduction = -(self.duration * self.power)
            self.modifier = Modifier(value=reduction, source=self)
            target.armor_modifiers.append(self.modifier)

        text = GameMessage(
            (RichText()
             .add(target.name, color=CORROSION)
             .add("подвергся коррозии.", color=CORROSION)
             ), delay=100
        )

        return text


    def on_turn_start(self, target):

        if target.armor < 0:
            text = GameMessage(
            (RichText()
             .add("Кожа", color=CORROSION)
             .add(target.name, color=CORROSION)
             .add("разъедается.", color=CORROSION)
             ), delay=100
        )

        else:
            text = GameMessage(
            (RichText()
             .add(target.name, color=CORROSION)
             .add("под действием коррозии.", color=CORROSION)
             ), delay=100
        )

        return text
    

    def on_turn_end(self, target):
        self.duration -= 1

        self.update_modifier()

        return ""
        

    def on_remove(self, target):
        target.armor_modifiers.remove(self.modifier) 


    def update_modifier(self):
        self.modifier.value = -(self.power * self.duration)   



@register_effect
class BlindEffect(StatusEffect):
    def __init__(self, duration, name="Ослепление", power=30):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration
        self.power = power


    def on_apply(self, actor, target):

        if has_effect(target, self.name):
            text = ""
        else:
            target.miss_chance += self.power

            text = GameMessage(
            (RichText()
             .add(target.name, color=BLIND)
             .add("ослеп.", color=BLIND)
             ), delay=100
        )

        return text
    

    def on_turn_start(self, target):
        text = GameMessage(
            (RichText()
             .add(target.name, color=BLIND)
             .add("все еще ослеплен.", color=BLIND)
             ), delay=100
        )
 
        return text

    
    def on_remove(self, target):
        target.miss_chance -= self.power
    



@register_effect
class RegenEffect(StatusEffect):
    def __init__(self, duration, power, name="Регенерация", stackable=False):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration
        self.power = power
        self.stackable = stackable


    def on_apply(self, actor, target):
        text = GameMessage(
            (RichText()
             .add("Раны", color=REGEN)
             .add(target.name, color=REGEN)
             .add("начинают затягиваться.", color=REGEN)
             ), delay=100
        )

        return text
    

    def on_turn_end(self, target):
        target.hp += self.power

        text = GameMessage(
            (RichText()
             .add(target.name)
             .add("регенерирует")
             .add(f"{self.power} ОЗ", color=REGEN)
             ), delay=100
        )

        self.duration -= 1
 
        return text



@register_effect
class DefendingEffect(Effect):

    def __init__(self, duration, power, name="Блок"):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration
        self.power = power

    
    def modify_incoming_damage(self, damage):
        return int(damage * self.power)
    



class EffectApply:
    def __init__(self, effect_cls, chance, duration, power=None):
        self.effect_cls = effect_cls
        self.chance = chance
        self.duration = duration
        self.power = power

    def try_apply(self, target, actor):
        roll = randint(1, 100)

        if roll <= self.chance:

            if self.power:
                effect = self.effect_cls(duration=self.duration, power=self.power)
            else:
                effect = self.effect_cls(duration=self.duration)

            return target.add_effect(effect, actor)
        
        return ""



EFFECT_NAMES = {
    "Poison": "Отравление",
    "Corrosion": "Коррозия",
    "Blind": "Ослепление",
    "Bleed": "Кровотечение",
    "Regen": "Регенерация"
}


# ---helper methods---

def has_effect(target, effect_name):
    for eff in target.effects:
        if eff.name == effect_name:
            return eff
        
    return False