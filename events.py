from abc import ABC, abstractmethod
from random import choice, choices
from entities import ENEMIES
from gamemessage import *
from loot import Loot, LootTable, get_random_loot, choose_random_item, get_loot

from dataclasses import dataclass
from typing import List, Tuple, Callable, Any, Dict
from utils import take_damage_to_player, start_combat_with_enemy
from colors import *




def combine_event_text(text, result, color=None):
    """Объединяет базовый текст события с результатом исхода.

    Если результат уже GameMessage, возвращаем два сообщения:
    1) текст события, 2) результат.
    Если результат список, сохраняем порядок и оборачиваем строки в GameMessage.
    """
    if isinstance(result, GameMessage):
        if text:
            return [simple_wrap_in_gamemessage(text, color=color), result]
        return result

    if isinstance(result, list):
        output = []
        if text:
            output.append(simple_wrap_in_gamemessage(text, color=color))
        for item in result:
            if isinstance(item, str):
                output.append(simple_wrap_in_gamemessage(item, color=color))
            else:
                output.append(item)
        return output

    if result is None:
        return simple_wrap_in_gamemessage(text, color=color)

    if isinstance(result, str):
        return simple_wrap_in_gamemessage(text + result, color=color)

    return [simple_wrap_in_gamemessage(text, color=color), result]


class Event(ABC):

    def __init__(self, name, desk, choices=None):
        self.name = name
        self.desk = desk
        self._choices = choices

    @property
    def choices(self):
        return self._choices

    @abstractmethod
    def start(self, target):
        return (self.desk + "\n" + 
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
    @abstractmethod
    def create(self, context):
        pass



class NothingEventFactory(EventFactory):
    def __init__(self, desk):
        self.desk = desk
    def create(self, context):
        return NothingEvent(self.desk)



class LootEventFactory(EventFactory):
    def __init__(self, desk):
        self.desk = desk
    def create(self, context):
        location = context["location"]
        return LootEvent(location.search_data["loot_pool"], self.desk)



class FightEventFactory(EventFactory):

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
            desk="Похоже, что боя не избежать...",
            choices=None) 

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
            result.append(simple_wrap_in_gamemessage(self.desk, color=SYSTEM))
            result.extend(game.enter_combat(self.enemy))
            return result
        
        elif text == "бежать":
            from actions import Run
            run_result = Run().execute(game.player, None, context)
            return run_result if isinstance(run_result, list) else [run_result]
        
        elif text == None:
            result.append(simple_wrap_in_gamemessage(self.desk, color=SYSTEM))
            result.extend(game.enter_combat(self.enemy))
            return result
        
        else:
            return ""
    


class LootEvent(Event):
    def __init__(self, item_pool, desk):
        self.item_pool = item_pool
        self.desk = "\n" + desk
        super().__init__(name="loot",
                         desk=self.desk,
                         choices=None)
        
    def start(self, context):
        return {"text": "", "next_state": None}
    
    def handle(self, text, context):
        result = []
        
        result.append(simple_wrap_in_gamemessage(self.desk))
        result.append(get_random_loot(self.item_pool, context))

        return result
        


class NothingEvent(Event):
    def __init__(self, desk):
        self.desk = desk

    def start(self, context):
       return {"text": "", "next_state": None}
    
    def handle(self, text, context):
        return simple_wrap_in_gamemessage(self.desk, color=SOUND, char_delay=SLOW_TEXT)
    



@dataclass
class Outcome:
    """Один возможный исход"""
    result: Any                    # строка или callable(context) -> str
    weight: int = 20



@dataclass
class Choice:
    """Один вариант выбора игрока"""
    name: str
    success: List[Outcome]
    failure: List[Outcome] = None
    description: str = ""



def create_risky_event(
    name: str,
    description: str,
    choices: List[Choice],
    color: tuple = None
) -> RiskyEvent:
    """
    Удобная фабрика рискованных событий.
    """
    choice_dict = {}
    
    for choice in choices:
        choice_dict[choice.name] = ChoiceOption(
            success_outcomes=[(o.weight, o.result) for o in choice.success],
            failure_outcomes=[(o.weight, o.result) for o in (choice.failure or [])],
            description=choice.description
        )
    
    return RiskyEvent(name=name, description=description, choices=choice_dict, color=color)




class RiskyEvent(Event):
    def __init__(self, 
                 name: str,
                 description: str,
                 choices: dict,
                 color: tuple):  # {"Выбор 1": ChoiceOption, "Выбор 2": ChoiceOption}
        super().__init__(name, description)
        self.description = description
        self._choices = choices
        self.color = color

    @property
    def choices(self):
        return list(self._choices.keys())


    def start(self, context):
        result = []

        result.append(simple_wrap_in_gamemessage(self.description, color=self.color))
        
        return {"text": result, "next_state": "event"}
    

    def handle(self, player_choice: str, context):
        player_choice = player_choice.strip().lower()
        option = None
        for choice_name, choice_option in self._choices.items():
            if choice_name.strip().lower() == player_choice:
                option = choice_option
                break

        if not option:
            return "Неизвестный выбор."

        return option.resolve(context, color=self.color)
    



class RiskyEventFactory:

    def __init__(self, event_key: str):
        self.event_key = event_key

    def create(self, context):
        if self.event_key not in RISKY_EVENTS:
            return NothingEventFactory("ОШИБКА: Событие не найдено").create(context)
        
        return RISKY_EVENTS[self.event_key]





class ChoiceOption:
    def __init__(self, 
                 success_outcomes: list,      # [(вероятность, результат), ...]
                 failure_outcomes: list = None,
                 description: str = ""):
        
        self.success_outcomes = success_outcomes
        self.failure_outcomes = failure_outcomes or []
        self.description = description

    def resolve(self, context, color: tuple = None):
        # Объединяем все возможные исходы
        all_outcomes = self.success_outcomes + self.failure_outcomes
        weights = [w for w, outcome in all_outcomes]
        results = [outcome for w, outcome in all_outcomes]

        chosen_result = choices(results, weights)[0]
        
        # Выполняем результат
        if callable(chosen_result):
            res = chosen_result(context)
            if isinstance(res, GameMessage):
                return res
            if isinstance(res, str):
                return simple_wrap_in_gamemessage(res, color=color)
            return res

        return simple_wrap_in_gamemessage(chosen_result, color=color)
    

# _____ EVENTS ______

RISKY_EVENTS = {}


def register_risky_event(key: str, event: RiskyEvent):
    RISKY_EVENTS[key] = event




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
                success=[
                    Outcome(lambda ctx: choose_random_item(
                        [("metal_wire", 5), ("stew_can", 3), ("small_medkit", 1)], ctx), 65),
                    Outcome(simple_wrap_in_gamemessage("Внутри оказалось пусто.", color=SYSTEM), 35),
                    ],
                failure=[
                    Outcome(lambda ctx: combine_event_text(
                        simple_wrap_in_gamemessage("Вас что-то цапает за руку!", color=WARNING),
                        take_damage_to_player(8, ctx)), 35)
                ]
            ),
            Choice(
                name="Пройти мимо",
                success=[
                    Outcome(simple_wrap_in_gamemessage("Не лучшая идея.", color=SOUND), 100)]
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
                success=[
                    Outcome(lambda ctx: combine_event_text(
                        simple_wrap_in_gamemessage("Вам повезло - контейнер оказался открыт."),
                        get_loot(
                            LootTable([
                                Loot("dry_fiber", quantity=3, weight=20),
                                Loot("colos_thorn", weight=10),
                                Loot("fleshy_fruit", weight=10),
                                Loot("bloody_colos_thorn", weight=1)
                            ], rolls=2), ctx),
                    ), 65),
                    Outcome(simple_wrap_in_gamemessage("Вам повезло - контейнер оказался открыт.\nЗаглядывая внутрь, "
                    "вы обнаруживаете, что он полностью пустой."), 35)
                    ],
                failure=[
                    Outcome(simple_wrap_in_gamemessage("Контейнер оказался заперт замком, который "
                    "никак не поддается.", color=SYSTEM), 30),
                    Outcome(lambda ctx: combine_event_text(
                        simple_wrap_in_gamemessage("Вы попадаете в засаду - буквально в "
                        "нескольких метрах от вас возникает существо.", color=RED),
                        start_combat_with_enemy(ENEMIES["colosnik"], ctx),
                    ))
                ]
            ),
            Choice(
                name="Обойти стороной",
                success=[
                    Outcome(simple_wrap_in_gamemessage("...", color=SOUND), 85)],
                failure=[
                    Outcome(lambda ctx: combine_event_text(
                        simple_wrap_in_gamemessage("Не успевая пройти и пяти метров, " \
                        "вы попадаете в засаду.", color=RED),
                        start_combat_with_enemy(ENEMIES["colosnik"], ctx),
                    ), 15)]
                   )
                ]
            )
)
