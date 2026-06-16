from events import *
from ..registry import EVENTS





EVENTS.register("default")(
    NothingEventFactory("ОШИБКА: Событие отсутствует или неправильно введен ключ")
)


EVENTS.register("something_on_ground")(
    LootEventFactory("Вы находите что-то интересное на земле.")
)

EVENTS.register("fight")(
    FightEventFactory()
)

EVENTS.register("leaf_noise")(
    NothingEventFactory(
        "Ветер задувает с северной стороны. " 
        "Слышен беспокойный шелест листвы."),
)

EVENTS.register("rain_beginning")(
    NothingEventFactory(
        "Облака сверху начинают сгущаться " 
        "и приобретать темно-серый оттенок. " 
        "Скоро начнется дождь.")
)

EVENTS.register("crow_sound")(
    NothingEventFactory(
        "Внимание привлекает "
        "гулкое карканье вороны где-то неподалеку."),
)

EVENTS.register("distant_howl")(
    NothingEventFactory(
        "Вдалеке раздаётся протяжный вой."
    ),
)

EVENTS.register("sun_piercing")(
    NothingEventFactory(
        "Сквозь густые кроны пробивается яркий луч солнца, освещая небольшой участок леса."
    ),
)

EVENTS.register("abandoned_backpack")(
    LootEventFactory(
        "Среди кустов лежит старый потрёпанный рюкзак. Похоже, его бросили в спешке."
    ),
)

EVENTS.register("hidden_cache")(
    LootEventFactory(
        "Вы замечаете подозрительно ровный холмик под листьями. Под ним — небольшой тайник."
    ),
)

EVENTS.register("tree_fall")(
    NothingEventFactory(
        "С громким треском рядом с вами падает огромное дерево. Вы чудом успеваете отскочить."
    ),
)

EVENTS.register("strange_symbol")(
    NothingEventFactory(
        "На коре большого дерева вырезан сложный символ. Он кажется свежим."
    ),
)
