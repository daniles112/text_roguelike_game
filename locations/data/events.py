from events import *
from ..registry import EVENTS





EVENTS.register()(
    NothingEventFactory(
        key="default",
        description="ОШИБКА: Событие отсутствует или неправильно введен ключ")
)


EVENTS.register()(
    LootEventFactory(
        key="something_on_ground",
        description="Вы находите что-то интересное на земле.")
)

EVENTS.register()(
    FightEventFactory(key="fight")
)

EVENTS.register()(
    NothingEventFactory(
        key="leaf_noise",
        description="Ветер задувает с северной стороны. " 
        "Слышен беспокойный шелест листвы."),
)

EVENTS.register()(
    NothingEventFactory(
        key="rain_beginning",
        description="Облака сверху начинают сгущаться "
        "и приобретать темно-серый оттенок. " 
        "Скоро начнется дождь.")
)

EVENTS.register()(
    NothingEventFactory(
        key="crow_sound",
        description="Внимание привлекает "
        "гулкое карканье вороны где-то неподалеку."),
)

EVENTS.register()(
    NothingEventFactory(
        key="distant_howl",
        description="Вдалеке раздаётся протяжный вой."
    ),
)

EVENTS.register()(
    NothingEventFactory(
        key="sun_piercing",
        description="Сквозь густые кроны пробивается яркий луч солнца, освещая небольшой участок леса."
    ),
)

EVENTS.register()(
    LootEventFactory(
        key="abandoned_backpack",
        description="Среди кустов лежит старый потрёпанный рюкзак. Похоже, его бросили в спешке."
    ),
)

EVENTS.register()(
    LootEventFactory(
        key="hidden_cache",
        description="Вы замечаете подозрительно ровный холмик под листьями. Под ним — небольшой тайник."
    ),
)

EVENTS.register()(
    NothingEventFactory(
        key="tree_fall",
        description="С громким треском рядом с вами падает огромное дерево. Вы чудом успеваете отскочить."
    ),
)

EVENTS.register()(
    NothingEventFactory(
        key="strange_symbol",
        description="На коре большого дерева вырезан сложный символ. Он кажется свежим."
    ),
)
