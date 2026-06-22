from abc import ABC, abstractmethod
from random import choice, randint 
from items import EquipItem
from gamemessage import *
from colors import *
from loot import get_random_loot
from effects import DefendingEffect, PoisonEffect, CorrosionEffect, BlindEffect




class Action(ABC):

    def __init__(self, action_name, consumes_turn=True):
        self.action_name = action_name
        self.consumes_turn = consumes_turn

    @abstractmethod
    def execute(self, actor, target, context):
        pass

    def __str__(self):
        return self.action_name
    

class CombatAction(ABC):

    priority = 0

    def __init__(self, action_name, consumes_turn=True):
        self.action_name = action_name
        self.consumes_turn = consumes_turn


    @abstractmethod    
    def prepare(self, intent, context):
        return []


    @abstractmethod    
    def resolve(self, intent, context):
        return []


    def __str__(self):
        return self.action_name
    


class Move(Action):
    def __init__(self):
        super().__init__("Переместиться")

    def execute(self, actor, target, context):
        return context["game"].move(target)

        

class Run(Action):
    def __init__(self):
        super().__init__("Убежать")

    def execute(self, actor, target, context):
        result = []

        roll = randint(0, 10)

        exits = list(context["location"].exits.keys())

        if not exits:
            return [simple_wrap_in_gamemessage("Бежать некуда!", color=YELLOW)]

        if roll > 5:
            new_location = choice(exits)
            context["game"].current_enemy = None
            actor.in_fight = False
            result.append(simple_wrap_in_gamemessage("Вы сбежали.", color=SYSTEM, char_delay=SLOW_TEXT, delay=100))
            result.extend(Move().execute(actor, new_location, context))
            return result
        
        elif actor.in_fight:
            return [simple_wrap_in_gamemessage("Сбежать не удалось.", color=SYSTEM, char_delay=SLOW_TEXT, delay=100)]
        
        else:
            result.append(simple_wrap_in_gamemessage("Сбежать не удалось.", color=SYSTEM, char_delay=SLOW_TEXT, delay=100))
            result.append(context["game"].current_event.handle(None, context))
            return result
            
            


class UseItem(Action):
    def __init__(self):
        super().__init__(action_name="Использовать", consumes_turn=True)

    def execute(self, actor, target, context):
        result = []

        item = target if target is not None else context["game"].selected_item

        if item is None:
            return [simple_wrap_in_gamemessage("Предмет не выбран.")]

        if isinstance(item, EquipItem):
            return actor.equipment.equip(item, actor)

        item_use_result = item.use(actor)

        if item.is_consumable:
            actor.inventory.remove_item(item.name)

        if not item_use_result:
            return [simple_wrap_in_gamemessage(f"Вы впустую потратили {item.name}.", color=MISS, char_delay=SLOW_TEXT)]
        
        result.append(item_use_result)

        return result

    

class OpenInventory(Action):
    def __init__(self):
        super().__init__("Инвентарь", consumes_turn=False)

    def execute(self, actor, target, context):
        game = context["game"]
        return game.open_inventory()
    


class Search(Action):
    def __init__(self, text=None):
        super().__init__("Обыскать", consumes_turn=False)
        self.text = text

    def execute(self, actor, target, context):
        result = []
        text_output = None

        context["location"].search_data["is_searched"] = True

        item_pool = context["location"].search_data.get("loot_pool", "default")

        roll = randint(0, 20)

        if roll > 15:
            text_output = get_random_loot(item_pool, context)
        elif roll > 10:
            text_output = simple_wrap_in_gamemessage("Вы быстро проходитесь по " \
            "всем интересным местам, но ничего не находите.", color=MISS)
        else:
            text_output = simple_wrap_in_gamemessage("Вы тратите умеренное количество на поиски. " \
            "Здесь ничего нет.", color=MISS)
            context["game"].world.danger_level += 1
        
        if self.text:
            result.append(simple_wrap_in_gamemessage(self.text))
        
        if isinstance(text_output, list):
            result.extend(text_output)
        else:
            result.append(text_output)

        return result
        




class Attack(CombatAction):

    priority = 10

    def __init__(self):
        super().__init__(action_name="Атака")


    def prepare(self, intent, context):
        return ""
        

    def resolve(self, intent, context):
        actor = intent.actor
        target = intent.target

        result = []

        weapon = actor.get_weapon()

        damage = calculate_damage(
            actor,
            target,
            weapon
        )

        #проверка на промах
        if not try_hit(actor, target):
            return show_miss(actor.name)


        damage = target.take_damage(damage)

        result.append(GameMessage(
                RichText()
                .add(f"[{actor.name}]", color=calculate_name_color(actor))
                .add("атакует")
                .add(f"[{target.name}]", color=calculate_name_color(target)), char_delay=FAST_TEXT, delay=100
            ))
        
        append_deal_damage(result, target, damage)
            

        effect_text = try_apply_all_effects(actor, target, weapon)

        result.extend(effect_text)

        return result
    

    


class HeavyAttack(CombatAction):
    priority = 1

    def __init__(self):
        super().__init__(action_name="Тяжелая атака")


    def prepare(self, intent, context):
        return [simple_wrap_in_gamemessage(f"{intent.actor.name} проводит тяжелую атаку.", char_delay=FAST_TEXT, delay=100)]
        

    def resolve(self, intent, context):
        result = []

        actor = intent.actor
        target = intent.target
        weapon = actor.get_weapon()

        if not try_hit(actor, target, hit_chance=70):
            return show_miss(actor.name)
        
        damage = calculate_damage(
            actor,
            target,
            weapon,
            extra_armor_pen=20,
            damage_multiplier=1.5
        )

        result.append(GameMessage(
                RichText()
                .add(f"[{actor.name}]", color=calculate_name_color(actor))
                .add("атакует")
                .add(f"[{target.name}]", color=calculate_name_color(target)), char_delay=FAST_TEXT, delay=100
            ))
        
        damage = target.take_damage(damage)
        
        append_deal_damage(result, target, damage)

        effect_text = try_apply_all_effects(actor, target, weapon)
        result.extend(effect_text)

        return result
    



class AmbushAttack(CombatAction):
    priority = 110

    def __init__(self):
        super().__init__(action_name="Внезапная атака")


    def prepare(self, intent, context):
        return [simple_wrap_in_gamemessage(f"{intent.actor.name} устраивает засаду.", char_delay=FAST_TEXT, delay=100)]
        

    def resolve(self, intent, context):
        result = []

        actor = intent.actor
        target = intent.target
        weapon = actor.get_weapon()

        if not try_hit(actor, target, hit_chance=120):
            return show_miss(actor.name)
        
        damage = calculate_damage(
            actor,
            target,
            weapon,
            extra_armor_pen=30,
            damage_multiplier=2.5
        )

        result.append(GameMessage(
                RichText()
                .add(actor.name)
                .add("использует внезапную атаку!"), char_delay=FAST_TEXT, delay=100
            ))
        
        damage = target.take_damage(damage)
        
        append_deal_damage(result, target, damage)

        effect_text = try_apply_all_effects(actor, target, weapon)
        result.extend(effect_text)

        return result





class PoisonStrike(CombatAction):
    priority = 15

    def __init__(self, duration=3):
        self.duration = duration
    
    def prepare(self, intent, context):
        return ""
    
    def resolve(self, intent, context):
        result = []

        target = intent.target
        actor = intent.actor

        if not try_hit(actor, target, hit_chance=120):
            return show_miss(actor.name)
        
        result.append(GameMessage(
                RichText()
                .add(actor.name)
                .add("плюет ядом!"), char_delay=FAST_TEXT, delay=100
            ))
        
        result.append(target.add_effect(PoisonEffect(self.duration), actor))

        return result



class CorrosionStrike(CombatAction):
    priority = 15

    def __init__(self, duration=3):
        self.duration = duration
        
    def prepare(self, intent, context):
        return ""
    
    def resolve(self, intent, context):
        result = []

        target = intent.target
        actor = intent.actor

        if not try_hit(actor, target, hit_chance=120):
            return show_miss(actor.name)
        
        result.append(GameMessage(
                RichText()
                .add(actor.name)
                .add("плюет кислотой!"), char_delay=FAST_TEXT, delay=100
            ))
        
        result.append(target.add_effect(CorrosionEffect(self.duration), actor))

        return result

    


class Defend(CombatAction):

    priority = 100

    def __init__(self):
        super().__init__(action_name="Блок")
    

    def prepare(self, intent, context):
        actor = intent.actor

        actor.add_effect(DefendingEffect(duration=1, power=0.5), actor)


    def resolve(self, intent, context):
        actor = intent.actor

        result = GameMessage(
                RichText()
                .add(actor.name)
                .add("ставит блок!"), char_delay=FAST_TEXT, delay=100
                )  

        return result

        


class SkipAction(CombatAction):
    def __init__(self):
        super().__init__(action_name="Пропуск")

    def prepare(self, intent, context):
        return ""

    def resolve(self, intent, context):
        return ""
        



class InAction(CombatAction):
    def __init__(self):
        super().__init__(action_name="Бездействие")

    def prepare(self, intent, context):
        return ""

    def resolve(self, intent, context):
        actor = intent.actor
        result = GameMessage(
                RichText()
                .add(actor.name)
                .add("бездействует."), char_delay=FAST_TEXT, delay=100
                )

        return result



class Swing(CombatAction):
    def __init__(self):
        super().__init__(action_name="Замах")

    def prepare(self, intent, context):
        actor = intent.actor
        return GameMessage(
                RichText()
                .add(actor.name)
                .add("замахивается."), char_delay=FAST_TEXT, delay=100
                )

    def resolve(self, intent, context):
        return []



class EnemyAttack(CombatAction):
    def __init__(self):
        super().__init__(action_name="Атака")


    def prepare(self, intent, context):
        return ""


    def resolve(self, intent, context):
        actor = intent.actor
        target = intent.target

        result = []

        #проверка на промах
        if not try_hit(actor, target):
            return show_miss(actor.name)
        
        damage = randomize_damage(actor.get_damage())

        damage = int((1 - target.armor / 100) * damage)

        totally_damage = target.take_damage(damage)

        result.append(GameMessage(
                RichText()
                .add(f"[{actor.name}]", color=calculate_name_color(actor))
                .add("атакует")
                .add(f"[{target.name}]", color=calculate_name_color(target)), char_delay=FAST_TEXT, delay=100
            ))
        
        append_deal_damage(result, target, totally_damage)

        effect_text = try_apply_all_effects(actor, target, weapon=None)
        result.extend(effect_text)

        return result




class ElementalSelfExplosion(CombatAction):
    def __init__(self, damage, element=None):
        super().__init__(action_name="Предсмертный взрыв")
        self.damage = damage
        self.element = element


    def prepare(self, intent, context):
        actor = intent.actor

        return [simple_wrap_in_gamemessage(f"{actor.name} внезапно раздувается.", char_delay=FAST_TEXT, delay=100)]

    
    def resolve(self, intent, context):
        actor = intent.actor
        target = intent.target

        result = []

        damage = int((1 - target.armor / 100) * self.damage)
        totally_damage = target.take_damage(damage)

        result.append(GameMessage(
                RichText()
                .add(f"[{actor.name}]", color=calculate_name_color(actor))
                .add("взрывается!"), delay=100
            ))
        
        append_deal_damage(result, target, totally_damage)
        
        if self.element:
            result.append(target.add_effect(self.element, actor))

        actor.hp = 0

        return result



class DustExplosion(CombatAction):
    def __init__(self):
        super().__init__(action_name="Пыльный взрыв")


    def prepare(self, intent, context):

        return ""

    
    def resolve(self, intent, context):
        actor = intent.actor
        target = intent.target

        result = []

        damage = randomize_damage(actor.get_damage())

        damage = int((1 - target.armor / 100) * (damage*3))
        totally_damage = target.take_damage(damage)

        result.append(GameMessage(
                RichText()
                .add(f"[{actor.name}]", color=calculate_name_color(actor))
                .add("использует пыльный взрыв!"), char_delay=FAST_TEXT, delay=100
            ))
        
        append_deal_damage(result, target, totally_damage)

        if randint(1, 10) < 8:
            result.append(target.add_effect(BlindEffect(duration=4), actor))

        return result



# help methods
def calculate_damage(actor,
                    target, 
                    weapon, 
                    extra_armor_pen=0,
                    damage_multiplier=1):
    damage = actor.get_damage()
    armor_pen = extra_armor_pen

    if weapon:
        armor_pen = weapon.armor_pen

    effective_armor = target.armor - armor_pen
    damage_after_mult = damage * damage_multiplier

    if effective_armor >= 0:
        armor_multiplier = 1 - (effective_armor / 100)
    else:
        armor_multiplier = 1 + (abs(effective_armor / 100))

    totally_damage = int(damage_after_mult * armor_multiplier)

    return max(0, totally_damage)
    


def append_effect_text(result, effect_text):
    if isinstance(effect_text, str):
        result.extend(effect_text.splitlines())
    elif isinstance(effect_text, list):
        result.extend(effect_text)
    else:
        result.append(str(effect_text))



def apply_weapon_effects(weapon, target, actor):
    result = []

    for effect in weapon.effects:
        text = effect.try_apply(target, actor)

        if text:
            result.append(text)

    return result



def try_apply_all_effects(actor, target, weapon):
    result = []

    if hasattr(actor, "status_elements"):
        if actor.status_elements:
            effect_text = actor.apply_effects(target)

            if effect_text:
                append_effect_text(result, effect_text)

    if weapon:
        effect_text = apply_weapon_effects(weapon, target, actor)

        if effect_text:
            append_effect_text(result, effect_text)

    return result



def try_hit(actor, target, hit_chance=100):

    miss_chance = actor.miss_chance
    dodge_chance = target.dodge_chance

    totally_hit_chance = hit_chance - (miss_chance + dodge_chance)
    totally_hit_chance = min(max(1, totally_hit_chance), 99)

    roll = randint(1, 100)

    return totally_hit_chance > roll



def randomize_damage(damage):

    damage = max(0, damage)
    low_d = max(1, int(damage * 0.7))
    high_d = max(low_d, int(damage * 1.3))
    damage = randint(low_d, high_d)

    return damage



def append_deal_damage(result, target, damage):

    result.append(GameMessage(
                RichText()
                .add(f"[{target.name}]", color=calculate_name_color(target))
                .add("получает")
                .add(damage, color=RED)
                .add("урона!", color=RED), char_delay=FAST_TEXT, delay=100
            ))
    



def show_miss(actor_name):

    return GameMessage(
                RichText().add(f"{actor_name} промахивается!", color=MISS), delay=100
            )


def calculate_name_color(entity):

    if type(entity).__name__ == "Player":
        return PLAYER_NAME
    
    elif type(entity).__name__ == "Enemy":
        return ENEMY_NAME