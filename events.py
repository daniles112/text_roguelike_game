from abc import ABC, abstractmethod
from random import choice, choices
from entities import ENEMIES
from gamemessage import *
from loot import Loot, LootTable, get_random_loot, choose_random_item, get_loot

from dataclasses import dataclass
from typing import List, Tuple, Callable, Any, Dict
from utils import take_damage_to_player, start_combat_with_enemy
from colors import *




class Event(ABC):

    def __init__(self, name, description, choices=None):
        self.name = name
        self.description = description
        self._choices = choices

    @property
    def choices(self):
        return self._choices

    @abstractmethod
    def start(self, target):
        return (self.description + "\n" + 
                "Как вы поступите?" + "\n".join(self.choices.keys()))
    

    def handle(self, text, context):

        text = text.strip().lower()
        action = None

        for choice_name, choice_callable in self.choices.items():
            if choice_name.strip().lower() == text:
                action = choice_callable
                break

        if not action:
            return "Неизвестное действие"
        
        return action(context)



class EventFactory(ABC):
    def __init__(self, key):
        self.key = key

    @abstractmethod
    def create(self, context):
        pass



class NothingEventFactory(EventFactory):
    def __init__(self, key, description):
        super().__init__(key)
        self.description = description
        
    def create(self, context):
        return NothingEvent(self.description)



class LootEventFactory(EventFactory):
    def __init__(self, key, description):
        super().__init__(key)
        self.description = description

    def create(self, context):
        location = context["location"]
        return LootEvent(location.loot_pool, self.description)



class FightEventFactory(EventFactory):

    def __init__(self, key):
        super().__init__(key)

    def create(self, context):
        weights = []
        enemies = []
        location = context["location"]

        for enemy, weight in location.enemy_pool:
            enemies.append(enemy)
            weights.append(weight)

        enemy_key = choices(enemies, weights)[0]
        enemy = ENEMIES[enemy_key].create()

        return FightEvent(enemy)



class FightEvent(Event):
    def __init__(self, enemy):
        self.enemy = enemy

        super().__init__(
            name="fight",
            description="Похоже, что боя не избежать...",
            choices={
                "Ждать": None,
                "Бежать": None
            }) 

    def start(self, context):
        result = []

        rich_text_1 = RichText().add("Вы замечаете движение...", color=RED)
        result.append(GameMessage(rich_text_1, char_delay=DRAMATIC_TEXT))

        return {"text": result, "next_state": "precombat"}
    
    
    def handle(self, text, context):
        result = []

        game = context["game"]
        
        if isinstance(text, str):
            text = text.strip().lower()

        if text == "ждать":
            result.append(simple_wrap_in_gamemessage(self.description, color=SYSTEM))
            result.extend(game.enter_combat(self.enemy))
            return result
        
        elif text == "бежать":
            from actions import Run
            run_result = Run().execute(game.player, None, context)
            return run_result if isinstance(run_result, list) else [run_result]
        
        elif text == None:
            result.append(simple_wrap_in_gamemessage(self.description, color=SYSTEM))
            result.extend(game.enter_combat(self.enemy))
            return result
        
        else:
            return ""
    


class LootEvent(Event):
    def __init__(self, item_pool, description):
        self.item_pool = item_pool
        self.description = description
        super().__init__(name="loot",
                         description=self.description,
                         choices=None)
        
    def start(self, context):
        return {"text": "", "next_state": None}
    
    def handle(self, text, context):
        result = []
        
        result.append(simple_wrap_in_gamemessage(self.description, color=YELLOW))
        result.append(get_random_loot(self.item_pool, context))

        return result
        


class NothingEvent(Event):
    def __init__(self, description):
        self.description = description

    def start(self, context):
       return {"text": "", "next_state": None}
    
    def handle(self, text, context):
        return simple_wrap_in_gamemessage(self.description, color=SOUND, char_delay=SLOW_TEXT)
    



@dataclass
class Outcome:
    """Один возможный исход"""
    result: Any                    # строка или callable(context) -> str
    weight: int = 20



@dataclass
class Choice:
    """Один вариант выбора игрока"""
    name: str
    outcomes: List[Outcome]
    description: str = ""


    def resolve(self, context, color: tuple = None):

        weights = [outcome.weight for outcome in self.outcomes]
        results = [outcome.result for outcome in self.outcomes]

        chosen_result = choices(results, weights)[0]
        
        # Выполняем результат
        if isinstance(chosen_result, list):
            # Обработка списка: может содержать GameMessage и/или callables
            result_list = []
            for item in chosen_result:
                if callable(item):
                    res = item(context)
                    result_list.append(res)
                elif isinstance(item, GameMessage):
                    result_list.append(item)
                elif isinstance(item, str):
                    result_list.append(simple_wrap_in_gamemessage(item, color=color))
                else:
                    result_list.append(item)
            return result_list
        
        if callable(chosen_result):
            res = chosen_result(context)
            if isinstance(res, GameMessage):
                return res
            if isinstance(res, str):
                return simple_wrap_in_gamemessage(res, color=color)
            return res

        return simple_wrap_in_gamemessage(chosen_result, color=color)



def create_risky_event(
    name: str,
    description: str,
    choices: List[Choice],
    color: tuple = None
) -> RiskyEvent:
    
    choices_dict = {
        choice.name.strip().lower(): choice.resolve
        for choice in choices
    }

    return RiskyEvent(name=name, description=description, choices=choices_dict, color=color)




class RiskyEvent(Event):
    def __init__(self, 
                 name: str,
                 description: str,
                 choices: dict,
                 color: tuple):  # {"выбор 1": callable, "выбор 2": callable}
        super().__init__(name, description)
        self.description = description
        self._choices = choices
        self.color = color

    @property
    def choices(self):
        return self._choices.keys()


    def start(self, context):
        result = []

        result.append(simple_wrap_in_gamemessage(self.description, color=self.color))
        
        return {"text": result, "next_state": "event"}
    

    def handle(self, player_choice: str, context):
        normalized_choice = player_choice.strip().lower()
        option = self._choices.get(normalized_choice)

        if not option:
            return "Неизвестный выбор."

        return option(context, color=self.color)
    



class RiskyEventFactory(EventFactory):

    def __init__(self, event_key: str):
        super().__init__(event_key)
        self.event_key = event_key

    def create(self, context):
        if self.event_key not in RISKY_EVENTS:
            return NothingEventFactory("ОШИБКА: Событие не найдено").create(context)
        
        return RISKY_EVENTS[self.event_key]






# _____ EVENTS ______

RISKY_EVENTS = {}



def register_risky_event(key: str, event: RiskyEvent):
    RISKY_EVENTS[key] = event




def loot(items: list[tuple], text=None):

    if text:
        return [
            simple_wrap_in_gamemessage(text, color=LOOT),
            lambda ctx: choose_random_item(items, ctx)
        ]
    
    return lambda ctx: choose_random_item(items, ctx)



def multiloot(loottable: LootTable[Loot], text=None):

    if text:
        return [
            simple_wrap_in_gamemessage(text, color=LOOT),
            lambda ctx: get_loot((loottable, ctx))
        ]
    
    return lambda ctx: get_loot(loottable, ctx)



def text(text, color=SYSTEM):
    return simple_wrap_in_gamemessage(text, color=color)



def damage(damage, text=None):

    if text:
        return [
            simple_wrap_in_gamemessage(text, color=WARNING),
            lambda ctx: take_damage_to_player(damage, ctx)
        ]
    
    return lambda ctx: take_damage_to_player(damage, ctx)



def fight(enemy_key, text):

    enemy = ENEMIES.get(enemy_key, None)

    if not enemy:
        return simple_wrap_in_gamemessage("У вас плохое предчувствие...", color=YELLOW)

    if text:
        return [
            simple_wrap_in_gamemessage(text, color=RED),
            lambda ctx: start_combat_with_enemy(enemy, ctx)
        ]
    
    return lambda ctx: start_combat_with_enemy(enemy, ctx)
    


# ______________________RISKY EVENTS______________________
register_risky_event(
    "crack_in_building",
     create_risky_event(
        name="crack_in_building",
        description="Проходя мимо одного из зданий, вы замечаете широкую щель. "
                    "Интуиция подсказывает вам, что внутри что-то может быть...",
        color = LOCATION,
        choices=[
            Choice(
                name="Просунуть руку",
                outcomes=[
                    Outcome(loot([("metal_wire", 5), ("stew_can", 3), ("small_medkit", 1)]), 65),
                    Outcome(text("Внутри оказалось пусто.", color=SYSTEM), 35),
                    Outcome(damage(8, "Вас что-то цапает за руку!"), 20)]
            ),
            Choice(
                name="Пройти мимо",
                outcomes=[
                    Outcome(text("- не лучшая идея.", color=SOUND), 100)]
                   )
                ]
            )
)



register_risky_event(
    "strange_container_grassfield",
     create_risky_event(
        name="strange_container_grassfield",
        description="Пробираясь через заросли, вы замечаете странный металлический "
                    "контейнер. Он лежит здесь давно, и покрыт слоем ржавчины, и, похоже, засохшей кровью. " \
                    "Неподалеку слышится странный шум в зарослях.",
        color = LOCATION,
        choices=[
            Choice(
                name="Попытаться открыть",
                outcomes=[
                    Outcome(multiloot(LootTable([
                                    Loot("dry_fiber", quantity=3, weight=20),
                                    Loot("colos_thorn", weight=10),
                                    Loot("fleshy_fruit", weight=10),
                                    Loot("bloody_colos_thorn", weight=1)], rolls=2), 
                                    text="Вам повезло - контейнер оказался открыт."), 65),
                    Outcome(text("Вам повезло - контейнер оказался открыт.\nЗаглядывая внутрь, "
                        "вы обнаруживаете, что он полностью пустой.", color=SYSTEM), 35),
                    Outcome(text("Контейнер оказался заперт замком, который "
                        "никак не поддается.", color=SYSTEM), 30),
                    Outcome(fight("colosnik", text="Вы попадаете в засаду - буквально в "
                        "нескольких метрах от вас возникает существо."), 45)
                        ]
                    ),
            Choice(
                name="Обойти стороной",
                outcomes=[
                    Outcome(text("...", color=SOUND), 85),
                    Outcome(fight("colosnik", text="Не успевая пройти и пяти метров, " 
                        "вы попадаете в засаду."), 15)
                        ]
                   )
                ]
            )
)
