from ..models import LocationObjectTemplate
from item_collections import ITEM_COLLECTIONS
from loot import get_loot
from utils import search_with_damage
from ..registry import OBJECTS





# ==================== DEFAULT ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="default",
        title="Отсутствующий объект",
        message="ОШИБКА: Объект отсутствует или неправильно введен ключ.",
        description="ОШИБКА: Объект отсутствует или неправильно введен ключ."
    )
)


# ==================== ОСНОВНЫЕ ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="berry_bush",
        title="Куст с ягодами",
        message="Неподалеку расположился странный на вид кустарник.",
        description="Вы подходите к пышному кустарнику. "
                    "На его ветвях расположены ягоды неизвестного вам до этого вида.",
        isinteractable=True,
        action_handler={
            "собрать": lambda ctx: get_loot(ITEM_COLLECTIONS["berry_bush"], ctx["player"]),
        }
    )
)


# ==================== ЛЕС ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="fallen_tree",
        title="Поваленное дерево",
        description="Вы подходите к поваленному дереву. Его кора полностью покрылась мхом, а в некоторых местах "
                    "выросли трутовики.",
        message="Огромное поваленное дерево преграждает путь. Ствол покрыт мхом и грибами.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["fallen_tree_loot"], ctx["player"]),
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="strange_mushroom",
        title="Странные грибы",
        description="Крупные, ярко-красные грибы с большими белыми пятнами. Шляпка вывернута наружу - на мухомор не похоже.",
        message="Вы замечаете старый пень, на котором проросли странные грибы.",
        isinteractable=True,
        action_handler={
            "собрать": lambda ctx: get_loot(ITEM_COLLECTIONS["strange_mushroom"], ctx["player"]),
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="dense_bush",
        title="Густые заросли",
        description="Вы подошли к кустарнику. На его ветках расположились острые колючки - лучше туда не лезть.",
        message="Перед вами расположился очень густой кустарник. Через него почти не видно, что за ним находится.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: search_with_damage(ITEM_COLLECTIONS["bush_loot"], ctx["player"], chance=65)
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="old_tree_stump",
        title="Старый пень",
        description="Вы подходите к пню. В одной из его трещин, кажется, что-то есть.",
        message="Неподалеку стоит одинокий, старый пень с глубокими трещинами.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["jewelry"], ctx["player"], chance=30)
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="hidden_cache",
        title="Зарытый тайник",
        description="Похоже, что это тайник.",
        message="Под слоем опавших листьев и земли виднеется искусственно созданный холмик. "
                "Кто-то явно пытался здесь что-то спрятать. Земля в этом месте немного рыхлее.",
        isinteractable=True,
        action_handler={
            "раскопать": lambda ctx: get_loot(ITEM_COLLECTIONS["hidden_cache_loot"], ctx["player"])
        },
        action_requirements={
            "раскопать": {"item": "shovel", "message": "Без лопаты не обойтись."}
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="ancient_oak",
        title="Древний дуб",
        description="",
        message="Неподалеку стоит огромный старый дуб, ствол которого в несколько обхватов. "
                "Его крона полностью закрывает небо.",
        isinteractable=False
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="mossy_rocks",
        title="Заросшие мхом валуны",
        description="",
        message="Вдалеке виднеются большие валуны, покрытые толстым слоем мха и лишайника.",
        isinteractable=False
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="twisted_trees",
        title="Искривлённые деревья",
        description="",
        message="Оглянувшись, вы замечаете несколько искривленных и скрученных деревьев.",
        isinteractable=False
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="abandoned_campsite",
        title="Заброшенная стоянка",
        description="",
        message="У одинокого дерева расположились остатки старого кострища, ржавый котелок и истлевшая палатка -"
                "здесь очень давно кто-то побывал.",
        isinteractable=False
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="giant_roots",
        title="Гигантские корни",
        description="",
        message="Мощные корни деревьев вылезли на поверхность, образуя естественные арки и препятствия.",
        isinteractable=False
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="faded_sign",
        title="Выцветшая табличка",
        description="",
        message="Вы видите старую, покосившуюся табличку с почти стёртой надписью.",
        isinteractable=False
    )
)


# ==================== КУХНЯ ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="kitchen_table",
        title="Кухонный стол",
        description="К стенке приставлен старый, деревянный стол. Он покрыт толстым слоем пыли.",
        message="К стенке приставлен старый, деревянный стол. Он покрыт толстым слоем пыли.",
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="old_fridge",
        title="Старый холодильник",
        description="Вы подходите к холодильнику. От запаха тухлятины у вас наворачиваются слезы.",
        message="В углу расположился ржавый холодильник с открытой дверцей. От него исходит неприятный запах.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["fridge_loot"], ctx["player"], chance=50),
            "закрыть": lambda ctx: {"type": "message", "text": "Вы закрыли дверцу."}
        }
    )
)


# ==================== СПАЛЬНЯ ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="collapsed_bed",
        title="Обвалившаяся кровать",
        description="Вы подходите к кровати.",
        message="К окну приставлена деревянная одноместная кровать с провалившимся матрасом.",
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="old_wardrobe",
        title="Старый шкаф",
        description="Вы подходите к шкафу. Несмотря на размеры, кажется, внутри ничего не осталось.",
        message="У стены стоит большой, платяной шкаф с разбитым зеркалом.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["wardrobe_loot"], ctx["player"]),
        }
    )
)


# ==================== ПОДВАЛ ====================

OBJECTS.register()(
    LocationObjectTemplate(
        uid="old_boxes",
        title="Старые картонные коробки",
        description="Вы приближаетесь к куче коробок. Картон полностью пропитался влагой.",
        message="В углу стоит гора потрепанных картонных коробок.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["basement_loot"], ctx["player"])
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="tools",
        title="Ящик с инструментами",
        description="Металлический ящик с инструментами.",
        message="На одной из полок металлического стеллажа виднеется небольшой красный ящичек.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["tools_loot"], ctx["player"])
        },
        action_requirements={
            "обыскать": {"item": "flashlight", "message": "В подвале слишком темно без фонарика."}
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="rusted_car",
        title="Заброшенная машина",
        description="Сильно проржавевший старый легковой автомобиль, местами заросший мхом. "
                    "Стёкла разбиты, капот приоткрыт, а кузов покрыт глубокими вмятинами.",
        message="Неподалеку вы обнаруживаете заброшенный автомобиль.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["car_loot"], ctx["player"]),
            "открыть багажник": lambda ctx: get_loot(ITEM_COLLECTIONS["car_trunk_loot"], ctx["player"])
        },
        action_requirements={
            "открыть багажник": {
                "item": "crowbar",
                "message": "Багажник сильно заклинило. Без лома не открыть."
            }
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="vending_machine",
        title="Торговый автомат",
        description="Вокруг автомата лежит битое стекло от панели. Внутри - "
                    "пустые упаковки от чипсов, батончиков и прочих закусок.",
        message="Вы замечаете разбитый торговый автомат.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["vending_loot"], ctx["player"]),
        }
    )
)

OBJECTS.register()(
    LocationObjectTemplate(
        uid="overturned_trash",
        title="Перевернутый мусорный контейнер",
        description="От мусорного контейнера, как и ожидалось, несет помоями.",
        message="Неподалеку расположился перевернутый мусорный контейнер.",
        isinteractable=True,
        action_handler={
            "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["garbage_loot"], ctx["player"], chance=50)
        }
    )
)