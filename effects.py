from abc import ABC, abstractmethod
from UI import GameMessage, TextPart, RichText, simple_wrap_in_gamemessage
from random import randint



class Modifier:
    def __init__(self, value, source=None):
        self.value = value
        self.source = source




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
    


class StatusEffect(Effect):
    def __init__(self, name, duration, power=0):
        super().__init__(name, duration, power)
        self.name = name
        self.duration = duration
        self.power = power



class PoisonEffect(StatusEffect):
    def __init__(self, duration, name="Яд"):
        super().__init__(name, duration)
        self.name = name
        self.duration = duration


    def on_apply(self, actor, target):
        text = GameMessage(
            (RichText()
             .add(target.name)
             .add("отравлен.")
             )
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
            .add(damage, color="red")
            .add("здоровья из-за отравления.")
            )
        ))

        return result
    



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
             .add(target.name)
             .add("истекает кровью.")
             )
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
            .add(damage, color="red")
            .add("здоровья из-за кровотечения.")
            )
        ))

        self.duration -= 1  

        return result


    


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
             .add(target.name)
             .add("подвергся коррозии.")
             )
        )

        return text


    def on_turn_start(self, target):

        if target.armor < 0:
            text = GameMessage(
            (RichText()
             .add("Кожа")
             .add(target.name)
             .add("разъедается.")
             )
        )

        else:
            text = GameMessage(
            (RichText()
             .add(target.name)
             .add("под действием коррозии.")
             )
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
             .add(target.name)
             .add("ослеп.")
             )
        )

        return text
    

    def on_turn_start(self, target):
        text = GameMessage(
            (RichText()
             .add(target.name)
             .add("все еще ослеплен.")
             ) 
        )
 
        return text

    
    def on_remove(self, target):
        target.miss_chance -= self.power
    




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
             .add("Раны")
             .add(target.name)
             .add("начинают затягиваться.")
             )
        )

        return text
    

    def on_turn_end(self, target):
        target.hp += self.power

        text = GameMessage(
            (RichText()
             .add(target.name)
             .add("регенерирует")
             .add(self.power, color="green")
             .add("ед. здоровья.")
             )
        )

        self.duration -= 1
 
        return text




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