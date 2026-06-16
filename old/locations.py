from loot import *
from events import *
from item_collections import ITEM_COLLECTIONS
from loot import ITEMS_POOL
from utils import search_with_damage
from random import choices, choice, randint, sample
from dataclasses import dataclass
from typing import Optional, Any




class Location:
    def __init__(
        self,
        uid,
        name,
        district,
        location_type,
        biome,
        description,
        exits,
        objects,
        events,
        enemy_pool,
        loot_pool,
        search_data = {
            "searchable": False,
            "is_searched": False
        },
        is_interior = False,
        building_id = None,
        is_building_entrance = False,
        parent_location=None,
    ):
        
        self.uid = uid
        self.name = name

        self.district = district
        self.location_type = location_type
        self.biome = biome

        self.description = description

        self.exits = exits
        self.is_interior = is_interior
        self.building_id = building_id    
        self.is_building_entrance = is_building_entrance
        self.parent_location = parent_location

        self.objects = objects

        self.events = events

        self.enemy_pool = enemy_pool
        self.loot_pool = loot_pool

        self.search_data = search_data



    def resolve_exit(self, direction, state):
        exit_obj = self.exits.get(direction)
        
        if not exit_obj:
            return None
        
        if exit_obj.target is not None:
            return exit_obj.target

        if exit_obj.exit_type == "building_exit":
            if self.parent_location:
                exit_obj.target = self.parent_location
                return self.parent_location
            else:
                return self

        target_type = exit_obj.exit_type
        forced_interior = target_type in ["house_interior", "house_kitchen", "house_bedroom", "basement", "room"]

        preferred_location_key = target_type if target_type != "normal" else None

        new_location = generate_location(
            state=state,
            parent=self,
            forced_interior=forced_interior,
            preferred_location_key=preferred_location_key
        )

        exit_obj.target = new_location

        back_key = "назад" if new_location.is_interior else "выйти"
        if back_key in new_location.exits:
            new_location.exits[back_key].target = self
    
        return new_location



class LocationType:
    def __init__(self,
                 key,
                 name,
                 descriptions,
                 biome_descriptions=None,
                 object_pool=None,
                 event_pool=None,
                 enemy_pool=None,
                 loot_pool=None,
                 event_chance = 100,
                 is_searchable=False,
                 exit_templates: dict = None
                 ):
        
        self.key = key
        self.name = name

        self.descriptions = descriptions

        self.biome_descriptions = biome_descriptions or {}

        self.object_pool = object_pool or {}
        self.event_pool = event_pool or {}
        self.loot_pool = loot_pool or {}
        self.enemy_pool = enemy_pool or {}

        self.event_chance = event_chance

        self.is_searchable = is_searchable

        self.exit_templates = exit_templates or {}




class Biome:
    def __init__(self,
                 key,
                 name,
                 danger_mod,
                 enemy_pool,
                 loot_pool=None,
                 object_pool=None,
                 event_pool=None):
        
        self.key = key
        self.name = name

        self.danger_mod = danger_mod

        self.object_pool = object_pool or {}
        self.event_pool = event_pool or {}
        self.loot_pool = loot_pool or {}
        self.enemy_pool = enemy_pool or {}




@dataclass
class Exit:
    direction: str         
    exit_type: str = "normal"
    target: Location = None
    description: str = ""        
    is_locked: bool = False
    required_key: Optional[str] = None
    can_be_generated: bool = True  




def generate_exits(location_type, biome, depth, is_interior=False) -> dict[str, Exit]:
    exits = {}

    mode = "indoor" if is_interior else "outdoor"

    templates = location_type.exit_templates.get(mode, []) if hasattr(location_type, 'exit_templates') else []

    if not templates:
        if not is_interior:
            exits["вперед"] = Exit(direction="вперед", description="Продолжить путь дальше", exit_type="normal")

        else:
            exits["назад"] = Exit(direction="назад", description="Выйти обратно", exit_type="building_exit")
        return exits


    for template in templates:

        if randint(1, 100) <= template.get("weight", 50):
            direction = template["dir"]
            
            exits[direction] = Exit(
                direction=direction,
                description=template.get("desc", direction),
                exit_type=template.get("target_type", "normal"),
                can_be_generated=True
            )

    if not exits and not is_interior:
        exits["вперед"] = Exit(direction="вперед", description="Продолжить путь дальше", exit_type="normal")

    return exits



def generate_location(state, parent=None, forced_interior=False, preferred_location_key=None):

    state.depth += 1

    district = state.current_district
    biome = BIOMES[state.current_biome]

    if forced_interior and parent and parent.building_id:
        # Если мы уже внутри здания — используем тот же building_id
        building_id = parent.building_id
    else:
        building_id = f"bld_{randint(10000,99999)}"

    if preferred_location_key and preferred_location_key in LOCATION_TYPES:
        location_type = LOCATION_TYPES[preferred_location_key]
    else:
        location_type_key = choice(DISTRICT_LOCATION_TYPES[district])
        location_type = LOCATION_TYPES[location_type_key]

    is_interior = forced_interior or (parent and parent.is_interior)

    if biome.key in location_type.biome_descriptions.keys():
        description = choice(location_type.biome_descriptions[biome.key])

    else:
        description = choice(location_type.descriptions)

    objects = generate_objects(location_type, biome)

    events = generate_events(location_type, biome)

    enemy_pool = choose_enemy_pool(location_type, biome)

    loot_pool = choose_loot_pool(location_type, biome)

    uid = f"loc_{randint(100000,999999)}"

    exits = generate_exits(location_type, biome, state.depth, is_interior)

    location = Location(
        uid=uid,
        name=location_type.name,
        district=district,
        location_type=location_type,
        biome=biome,
        description=description,
        exits=exits,
        objects=objects,
        events=events,
        enemy_pool=enemy_pool,
        loot_pool=loot_pool,
        search_data={
            "searchable": location_type.is_searchable,
            "is_searched": False
        },
        is_interior=is_interior,
        parent_location=parent,
        building_id=building_id
    )

    if forced_interior and parent and not parent.is_interior:
        location.is_building_entrance = True

    if location.is_interior and "назад" not in location.exits and "выйти" not in location.exits:
        location.exits["назад"] = Exit(
            direction="назад",
            description="Вернуться обратно",
            exit_type="building_exit"
        )

    state.try_change_district(location)
    state.try_change_biome(location)

    return location




def generate_objects(location_type, biome):

    candidates = list(location_type.object_pool.items())
    candidates.extend(list(biome.object_pool.items()))

    if not candidates:
        return []

    count = randint(1, min(3, len(candidates)))
    objects = []

    for _ in range(count):
        keys, weights = zip(*candidates)
        selected_key = choices(keys, weights=weights, k=1)[0]

        current_object_template = OBJECTS.get(selected_key, OBJECTS["default"])
        objects.append(current_object_template.create())

        candidates = [pair for pair in candidates if pair[0] != selected_key]

    return objects



def generate_events(location_type, biome):

    if location_type.event_chance > randint(0, 100):
        return None

    candidates = list(location_type.event_pool.items())
    candidates.extend(list(biome.event_pool.items()))

    if not candidates:
        return None

    keys, weights = zip(*candidates)
    selected_key = choices(keys, weights=weights, k=1)[0]

    current_event = EVENTS.get(selected_key, EVENTS["default"])
   
    return current_event




def choose_enemy_pool(location_type, biome):

    biome_enemy_pool = list(biome.enemy_pool.items())

    if location_type.enemy_pool:
        location_enemy_pool = list(location_type.enemy_pool.items())
    else:
        location_enemy_pool = biome_enemy_pool

    return choice([biome_enemy_pool, location_enemy_pool])



# ПЕРЕДЕЛАТЬ !!!
def choose_loot_pool(location_type, biome):

    if location_type.loot_pool:
        location_loot_pool = location_type.loot_pool
    else:
        location_loot_pool = "default"

    if biome.loot_pool:
        biome_loot_pool = biome.loot_pool
    else:
        biome_loot_pool = location_loot_pool

    return choice([location_loot_pool, biome_loot_pool])



class WorldState:
    def __init__(self):
        self.depth = 1
        self.danger_level = 1

        self.current_district = "forest"
        self.current_biome = "normal"

        self.biome_steps_counter = 0

        self.visited_locations = set()


    def try_change_district(self, location):
        if location.is_interior:
            return

        if self.depth % 5 == 0:
            possible_districts, weights = zip(*DISTRICT_TRANSITIONS[self.current_district])
            self.current_district = choices(possible_districts, weights)[0]


    def try_change_biome(self, location):
        if location.is_interior:
            return

        self.biome_steps_counter += 1

        if self.biome_steps_counter > 3:
            self.biome_steps_counter = 0

            if randint(0, 1):
                biome_keys = [key for key, w in BIOMES_CHANCES.items() if key != self.current_biome]
                biome_weights = [w for key, w in BIOMES_CHANCES.items() if key != self.current_biome]

                self.current_biome = choices(biome_keys, biome_weights)[0]






BIOMES = {
    "normal": Biome(
        key="normal",
        name="Обычная зона",
        danger_mod=1.0,
        enemy_pool={
            "dog": 6,
            "big_rat": 4
        },
        loot_pool=ITEMS_POOL["garbage"],
        object_pool=None,
        event_pool=None
    ),

    "overgrown": Biome(
        key="overgrown",
        name="Заросшая зона",
        danger_mod=1.3,
        enemy_pool={
            "leaf_crawler": 10,
            "thorny_loach": 6,
            "leaf_gnawer": 3,
            "dog": 1
        },
        loot_pool=ITEMS_POOL["overgrown"],
        object_pool=None,
        event_pool=None
    ),
}


# Сделать зависимости от depth
BIOMES_CHANCES = {
    "normal": 10,
    "overgrown": 3
}


LOCATION_TYPES = {
    "forest_belt": LocationType(
        key="forest_belt",
        name="Лесополоса",
        descriptions=[
            "Вы находитесь на лесополосе. "
            "Несколько сотен хвойных деревьев выстроились в линии, "
            "словно ряды могильных крестов на заброшенном кладбище." ,

            "Вы проходите мимо лесополосы. " 
            "Справа от нее - трасса, по которой уже давно никто не передвигается. "
            "Неподалеку - знак-ограничитель: 60.",

            "Сотни пышных, хвойных деревьев выстроились в несколько рядов - вы "
            "пересекаете лесополосу.",

            "Вы передвигаетесь сквозь гущу хвойных деревьев. "
            "Справа от вас - дорога. Слева - пустое и безжизненное поле, простирающееся на десятки километров."
        ],
        biome_descriptions={
            "overgrown": [
                "Несколько сотен колоссальных деревьев выстроились в несколько рядов. "
                "Их столбы полностью скрыты под густым слоем странной листвы. "
                "Трава в этом месте очень высокая - примерно по колено.",

                "Вы проходите мимо лесополосы - сотни " 
                "странных деревьев с густой листвой выстроились в линии. "
                "Справа от лесополосы - трасса, асфальт которой полностью "
                "пророс каким-то лианами. Передвигаться по ней просто невозможно.",

                "Сотни громадных и пышных деревьев выстроились в несколько рядов - вы "
                "пересекаете заросшую лесополосу. Деревья в этом месте не такие, "
                "какими вы привыкли их видеть.",

                "Вы пробираетесь сквозь гущу гигантских деревьев, заросших странным мхом. "
                "Справа от вас - дорога, проросшая высокой травой. Слева - густое, зеленое и непроходимое поле, "
                "напрочь заросшее высокими зарослями."
                ]
            },
        object_pool={
            "berry_bush": 11,
            "fallen_tree": 11,
            "strange_mushroom": 3,
            "dense_bush": 11,
            "old_tree_stump": 2,
            "twisted_trees": 5,
            "abandoned_campsite": 5,
            "giant_roots": 3,
            "faded_sign": 6,
            "hidden_cache": 2,
        },
        event_pool={
            "fight": 4,
            "crow_sound": 10,
            "leaf_noise": 10,
            "distant_howl": 10,
            "sun_piercing": 7,
            "abandoned_backpack": 5,
            "hidden_cache": 2,
            "tree_fall": 1,
            "strange_symbol": 2
        },
        event_chance=50,
        exit_templates={
        "outdoor": [                    
            {"dir": "вперед", "weight": 100, "target_type": "normal", "desc": "Продолжить путь"},
            {"dir": "свернуть налево",  "weight": 60,  "target_type": "forest_depths", "desc": "Пойти налево"},
            {"dir": "свернуть направо",  "weight": 60,  "target_type": "forest_road", "desc": "Пойти направо"},
            ]
        },
        loot_pool="forest_hidden"
        
    ),

    "forest_depths": LocationType(
        key="forest_depths",
        name="Лес",
        descriptions=[
            "Вы углубляетесь в лес. Деревья здесь стоят плотно, "
            "почти не пропуская солнечный свет. Под ногами — толстый слой прелой листвы и мха.",
            
            "Лес вокруг становится всё гуще и темнее. Высокие кроны полностью закрывают небо. "
            "Здесь царит полумрак даже в солнечный день.",
            
            "Вы находитесь в глубине леса. Воздух влажный и тяжёлый. "
            "Тишина прерывается только редкими звуками неизвестного происхождения.",
            
            "Гигантские старые деревья возвышаются вокруг вас. "
            "Их стволы покрыты толстым слоем мха, а корни переплетаются в сложный лабиринт на поверхности.",
            
            "Лес здесь выглядит первозданным и недружелюбным. "
            "Свет едва пробивается сквозь плотный полог листвы, создавая причудливые тени."
        ],
        biome_descriptions={
            "overgrown": [
                "Вы пробираетесь сквозь по-настоящему дикий, заросший лес. "
                "Гигантские деревья обвиты толстыми чёрно-зелёными лианами, "
                "а земля покрыта ковром из папоротников и странных растений.",
                
                "Вы проникли в глубь заросшего леса. Деревья здесь достигают невероятной высоты, "
                "их стволы полностью скрыты под слоем мха и толстых лиан. Свет почти не доходит до земли.",
                
                "Вы оказались в сердце заросшей чащи. Растительность здесь агрессивна — она оплетает всё вокруг.",
            ]
        },
        object_pool={
            "berry_bush": 10,
            "fallen_tree": 10,
            "strange_mushroom": 5,
            "dense_bush": 7,
            "old_tree_stump": 4,
            "ancient_oak": 7,
            "mossy_rocks": 5,
            "twisted_trees": 4,
            "abandoned_campsite": 3,
            "giant_roots": 3,
        },
        event_pool={
            "fight": 25,
            "crow_sound": 15,
            "leaf_noise": 15,
            "distant_howl": 15,
            "sun_piercing": 10,
            "hidden_cache": 3,
            "tree_fall": 2,
            "strange_symbol": 5
        },
        exit_templates={
            "outdoor": [
                {"dir": "вперед", "weight": 100, "target_type": "forest_depths", "desc": "Продолжить углубляться в лес"},
                {"dir": "поискать выход", "weight": 20, "target_type": "normal", "desc": "Выйти из леса"},
            ]
        },
        loot_pool="forest_hidden"
    ),

    "forest_road": LocationType(
        key="forest_road",
        name="Лесная трасса",
        descriptions=[
            "Вы проходите трассу, по обе стороны которой находится лес. "
            "Деревья в округе густые, преимущественно хвойные.",

            "Передвигаясь по трассе, окружающий лес становился то гуще, то реже. " 
            "Местами, дорога проваливалась. Старый, потрепанный асфальт впитал в себя запах сырости.",

            "Вы вышли на обочину. Трасса, ведущая вдаль, скрывается под туманом. "
            "Вокруг - лишь тихий лес.",

            "Вы вышли на давно позабытую трассу. По ней уже вряд-ли что-то передвигается. "
            "Асфальт местами провалился - где-то даже отсутствуют целые куски. "
            "По обе стороны расположился густой, хвойный лес."
        ],
        biome_descriptions={
            "overgrown": [
                "Вы проходите трассу, по обе стороны которой находится густой, "
                "напрочь заросший лес. Сама трасса больше походит на зеленый ковер: "
                "трава, папоротники и прочая растительность ее полностью поглотили."

                "Передвигаясь по трассе, окружающий лес становился все гуще. Деревья, высоту "
                "которых определить на глаз просто невозможно, стояли чуть ли не вплотную друг к другу. " 
                "Асфальт на дороге пал под толстыми стеблями папортников, которые агрессивно "
                "прорастали всюду.",

                "Вы вышли на обочину. Трава заполонила эту часть: она прорастала всюду. "
                "Высокая и прочная, она пробивалась сквозь асфальт. Вокруг - такой же агрессивный "
                "и зеленый, густой лес.",

                "Вы вышли на давно позабытую, заросшую трассу. По ней не то, что "
                "на машине - даже пешком передвигаться становится крайне затруднительно. "
                "Асфальт везде пророс какими-то стеблями и лианами, вечно цепляющими ноги. "
                "Лес в округе тоже подвергся мутации: толстые, густые деревья взымались далеко ввысь, "
                "словно массивные, заросшие небоскребы."
            ]
        },
        object_pool={"rusted_car": 1,
                     "faded_sign": 25},
        event_pool={
            "fight": 1,
            "leaf_noise": 7,
            "crow_sound": 7,
        }
    ),

    "abandoned_house": LocationType(
        key="abandoned_house",
        name="Заброшенный дом",
        descriptions=[
            "Вы стоите перед типичным одноэтажным домом пригорода. Крыша провалилась "
            "в одном месте, а окна зияют чёрными провалами. Дверь висит на одной петле.",
    
            "Перед вами заброшенный двухэтажный коттедж с обвалившимся крыльцом. На стене всё ещё висит"
            " покосившаяся табличка с номером дома. Вокруг разбросаны детские игрушки, потемневшие от времени.",
    
            "Вы наткнулись частный дом с остатками белого забора. Часть фасада обгорела, "
            "будто здесь когда-то был небольшой пожар. Из разбитых окон торчат обрывки занавесок.",
    
            "Вы подходите к аккуратному когда-то домику. Сейчас он выглядит так, "
            "будто его бросили в спешке: дверь распахнута, во дворе стоит ржавый детский велосипед.",
    
            "Вы замечаете одноэтажный дом с провалившейся крышей. Краска полностью слезла с его стен. "
            "На лужайке перед домом - высохшие остатки сада.",
            ],
        biome_descriptions={
            "overgrown": [
                "Перед вами картина: дом, который почти полностью поглощён растительностью. Толстые лианы оплетают стены, "
                "а через разбитые окна проросли целые кусты. "
                "Крыша покрыта слоем мха и странными ярко-зелёными растениями.",
        
                "Вы стоите перед заросшим двухэтажным домом. "
                "Гигантские папоротники и вьющиеся стебли полностью закрывают первый этаж. "
                "Из окон второго этажа свисают тяжёлые плети лиан.",
        
                "Перед вами - когда-то белый дом, который теперь почти не отличим от зелёного холма. "
                "Мутировавшая растительность проросла сквозь стены и крышу, разрывая кирпич и дерево.",
        
                "Вы пришли к заброшенному особняку в пригороде. Деревья проросли прямо сквозь фундамент, "
                "а крыльцо превратилось в сплошной ковёр из мха и мелких цветущих растений.",
        
                "Вы замечаете дом, который буквально разрывает изнутри странная, агрессивная флора. "
                "Через трещины в стенах пробиваются толстые, мясистые стебли с яркими ягодами.",
        
                "Вы наткнулись на полуразрушенный дом, увитый чёрно-зелёными лианами с шипами. "
                "Некоторые лианы настолько толстые, что выглядят как небольшие деревья, выросшие сквозь постройку."
            ]
        },
        exit_templates={
        "outdoor": [                    
            {"dir": "пройти мимо", "weight": 100, "target_type": "normal", "desc": "Продолжить путь дальше"},
            {"dir": "войти",  "weight": 100,  "target_type": "house_interior", "desc": "Войти в дом"},
            ]
        }
    ),

    "house_interior": LocationType(
        key="house_interior",
        name="Заброшенный дом",
        descriptions=[
            "Вы заходите внутрь заброшенного дома. В воздухе стоит тяжёлый запах пыли и плесени.",
            "Вы находитесь в коридоре старого дома. Пол скрипит под ногами, обои висят клочьями.",
            "Полумрак внутри дома. Свет едва пробивается сквозь грязные окна и трещины в стенах.",
            "Типичная обстановка заброшенного жилья: перевернутая мебель, разбитое стекло и следы мародеров."
        ],
        biome_descriptions={
        "overgrown": [
            "Внутри дома буйствует растительность. Лианы пролезли сквозь разбитые окна и обвивают стены.",
            "Дом изнутри почти превратился в оранжерею. Толстые стебли обвивают стены, а мох покрывает пол и потолок.",
            "Через дыры в крыше и стенах проросли огромные папоротники. Пол покрыт слоем влажной земли."
            ]
        },
        exit_templates={
        "indoor": [
            {"dir": "выйти",     "weight": 100, "target_type": "building_exit",   "desc": "Выйти из дома"},
            {"dir": "кухня",     "weight": 70,  "target_type": "house_kitchen",   "desc": "Зайти на кухню"},
            {"dir": "спальня",   "weight": 65,  "target_type": "house_bedroom",   "desc": "Зайти в спальню"},
            {"dir": "гостиная",  "weight": 60,  "target_type": "house_room",  "desc": "Зайти в гостиную"},
            {"dir": "подвал",    "weight": 20,  "target_type": "stairs_down", "desc": "Спуститься в подвал"},
            ]
        },
        object_pool={
            "old_wardrobe": 5,
            "collapsed_furniture": 6,
            "photo_frames": 4,
            "broken_mirror": 3
        },
        event_pool={
            "fight": 4,
            "creak_floor": 7,
            "find_note": 5,
            "collapse": 2
        },
        is_searchable=True,
        loot_pool="room"
    ),
    
    "house_kitchen": LocationType(
        key="house_kitchen",
        name="Кухня",
        descriptions=[
            "Вы заходите на кухню. Старые шкафы висят криво, на столе стоит посуда, покрытая толстым слоем пыли.",
            "Типичная кухня частного дома. Холодильник открыт, внутри — плесень и остатки еды.",
            "На кухне царит беспорядок. Разбитая посуда хрустит под ногами, а в раковине - застоявшаяся вода."
            ],
        biome_descriptions={
            "overgrown": [
                "Кухня густо заросла. Через разбитое окно пророс огромный куст, а по стенам ползут лианы.",
                "В кухне растительность чувствует себя как дома. На столе и в шкафах растут странные грибы и мох."
                ]
            },
        exit_templates={
            "indoor": [
                {"dir": "назад",    "weight": 100, "target_type": "house_interior", "desc": "Вернуться в коридор"},
                ]
            },
        object_pool={
            "kitchen_table": 6,
            "old_fridge": 4,
            "cabinets": 7,
            "canned_food": 8
            },
            is_searchable=True,
            loot_pool="kitchen"
        ),

    "house_bedroom": LocationType(
        key="house_bedroom",
        name="Спальня",
        descriptions=[
            "Вы заходите в спальню. Старая кровать стоит у стены, на ней всё ещё лежит истлевшее постельное бельё.",
            "Детская спальня. На стенах выцветшие обои с рисунками, а на полу разбросаны игрушки.",
            "Спальня хозяев дома. Большой шкаф-купе приоткрыт, а внутри висит старая одежда."
        ],
        biome_descriptions={
            "overgrown": [
                "В спальне через окно проросло дерево. Корни разломали пол, а ветви касаются потолка.",
                "Спальня полностью заросла. Кровать утопает в густом мхе и вьющихся растениях."
            ]
        },
        exit_templates={
            "indoor": [
                {"dir": "назад",   "weight": 100, "target_type": "house_interior", "desc": "Вернуться обратно"},
            ]
        },
        object_pool={
            "collapsed_bed": 7,
            "old_wardrobe": 6,
            "personal_items": 5
        },
        is_searchable=True,
        loot_pool="bedroom"
    ),

    "house_room": LocationType(
        key="house_room",
        name="Гостиная",
        descriptions=[
            "Просторная гостиная с большим окном. Мебель перевёрнута, на стене висит старый телевизор.",
            "Вы в гостиной. Посреди комнаты стоит диван, покрытый пылью и плесенью.",
            "Когда-то уютная гостиная. Сейчас здесь царит хаос: разбитые вазы, упавшие полки."
        ],
        biome_descriptions={
            "overgrown": [
                "Гостиная превратилась в мини-джунгли. Растения заполонили всю комнату.",
                "Через большую трещину в стене в гостиную проникли толстые лианы и папоротники."
            ]
        },
        exit_templates={
            "indoor": [
                {"dir": "назад",    "weight": 100, "target_type": "house_interior", "desc": "Вернуться в коридор"},
            ]
        },
        is_searchable=True,
        loot_pool="room"
    ),

    "basement": LocationType(
        key="basement",
        name="Подвал",
        descriptions=[
            "Вы спускаетесь в тёмный и сырой подвал. Здесь особенно сильно пахнет плесенью.",
            "Подвал старого дома. По стенам течёт вода, на полу стоят лужи.",
            "Тёмный подвал, заваленный старыми вещами и ящиками."
        ],
        biome_descriptions={
            "overgrown": [
                "Подвал густо зарос странными светящимися грибами и мхом.",
                "В подвале растения чувствуют себя особенно хорошо — здесь влажно и темно."
            ]
        },
        exit_templates={
            "indoor": [
                {"dir": "назад", "weight": 100, "target_type": "house_interior", "desc": "Подняться наверх"}
            ]
        },
        object_pool={
            "old_boxes": 8,
            "tools": 5,
            "hidden_stash": 3
        },
        event_pool={
            "fight": 6,          
            "creak_floor": 4,
            "find_note": 4
        },
        is_searchable=True,
        loot_pool="basement"
    ),


    "street": LocationType(
        key="street",
        name="Улица",
        descriptions=[
            "Вы находитесь на полуразрушенной улице. "
            "В воздухе чувствуется запах строительной пыли.",

            "Вас окружает несколько разрушенных многоквартирных домов. " 
            "Судя по всему, обвал произошел еще давно.",

            "Вы вышли на пустую, ничем не примечательную улицу.",

            "Несколько многоэтажных зданий выстроились в ряд по обе стороны. "
            "Все окна выбиты. На дорожках валяются обломки и бытое стекло в перемешку с мусором. "
        ],
        biome_descriptions={
            "overgrown": [
                "Вы находитесь на разросшейся улице. "
                "Густая, зеленая и высокая трава прорывается сквозь асфальт.",

                "Вас окружает несколько заросших растительностью многоэтажных зданий. "
                "Толстые, зеленые лианы обвивают столбы и здания в округе.",

                "Вы вышли на улицу, сплошь и всюду заполненную разными типами растений. "
                "От небольших - папоротников с необычной листвой, до гигантских - "
                "зеленых столбов, возвышающихся ввысь на десятки метров.",

                "По обе стороны расположились многоэтажки, заросшие подобием мха и обвитые лианами."
                "Окна выбиты - растительность добралась до внутренностей. "
            ]
        },
        exit_templates={
        "outdoor": [                    
            {"dir": "вперед", "weight": 100, "target_type": "normal", "desc": "Продолжить путь"},
            {"dir": "свернуть налево",  "weight": 60,  "target_type": "normal", "desc": "Пойти налево"},
            {"dir": "свернуть направо",  "weight": 60,  "target_type": "normal", "desc": "Пойти направо"},
                ]
        }
    )

}




DISTRICT_LOCATION_TYPES = {
    "forest": [
        "forest_belt",
        "forest_road"
    ],

    "suburb": [
        #"small_shop",
        #"yard",
        "abandoned_house",
    ],

    "town": [
        "street",
        "shop",
        "square"
    ],

    "industrial": [
        "warehouse",
        "factory",
        "railway"
    ]
}


DISTRICT_TRANSITIONS = {
    "forest": [
        ("forest", 55),
        ("suburb", 45)
    ],

    "suburb": [
        ("suburb", 50),
        ("forest", 20),
        ("town", 30)
    ],

    "town": [
        ("town", 70),
        ("???", 10),
        ("industrial", 20)
    ],

    "industrial": [
        ("industrial", 70),
        ("town", 30)
    ]
}




class LocationObject:
    def __init__(self,
                uid, 
                title, 
                description, 
                message, 
                isinteractable=False,
                isdisposable=True,
                action_handler=None,
                action_requirements=None,
                loot_table=None
    ):
        
        self.uid = uid
        self.title = title
        self.description = description
        self.message = message
        self.isinteractable = isinteractable
        self.isdisposable = isdisposable
        self.used_once = False
        self.action_handler = action_handler or {}
        self.action_requirements = action_requirements or {}
        self.loot_table = loot_table or []

    
    @property
    def can_interact(self):
        return not self.isdisposable or (self.isdisposable and not self.used_once)


    def can_perform_action(self, action, player):
        if not self.action_requirements:
            return True, ""
        
        specific_reqs = self.action_requirements.get(action, {})
        can, reason = self._check_requirements(specific_reqs, player)
        if not can:
            return False, reason

        return True, ""


    def _check_requirements(self, req_dict: dict, player) -> tuple[bool, str]:

        if not req_dict:
            return True, ""

        for req_type, value in req_dict.items():
            if req_type == "item":

                if isinstance(value, str):
                    item_key, count = value, 1
                elif isinstance(value, (list, tuple)):
                    item_key, count = value[0], value[1] if len(value) > 1 else 1
                else:
                    item_key = value.get("key", value)
                    count = value.get("count", 1)

                if not player.has_item(item_key, count):
                    msg = req_dict.get("message") or f"Для этого нужен {item_key}."
                    return False, msg

            elif req_type == "message":
                continue 

        return True, ""
        

    def interact(self, action, context):
        player = context["player"]

        can, reason = self.can_perform_action(action, player)
        if not can:
            return {"type": "message", "text": reason}
        
        handler = self.action_handler.get(action)

        if callable(handler):
            return handler(context)
        
        return {"type": "message", "text": handler or f"Вы выполнили действие: {action}"}




def create_gather_template(uid, 
                  title, 
                  description, 
                  message, 
                  loot_table=None):
    
    return LocationObjectTemplate(
        uid,
        title,
        description,
        message,
        loot_table=loot_table, 
        isinteractable=True,
        action_handler={
            "cобрать": lambda ctx: get_loot(loot_table, ctx["player"])
            }
    )





class LocationObjectTemplate:
    def __init__(self,
                 uid, 
                 title, 
                 description, 
                 message, 
                 isinteractable=False,
                 isdisposable=True,
                 action_handler=None,
                 action_requirements=None,
                 loot_table=None
    ):
        self.uid = uid
        self.title = title
        self.description = description
        self.message = message
        self.isinteractable = isinteractable
        self.isdisposable = isdisposable
        self.action_handler = action_handler or {}
        self.action_requirements = action_requirements or {}
        self.loot_table = loot_table or []


    def create(self):
        return LocationObject(
            uid=self.uid,
            title=self.title,
            description=self.description,
            message=self.message,
            isinteractable=self.isinteractable,
            isdisposable=self.isdisposable,
            action_handler=self.action_handler,
            action_requirements=self.action_requirements,
            loot_table=self.loot_table
        )


OBJECTS = { 
    "default": LocationObjectTemplate(uid="default",
                                          title="Отсутствующий объект",
                                  message="ОШИБКА: Объект отсутствует или неправильно введен ключ.",
                                  description="ОШИБКА: Объект отсутствует или неправильно введен ключ."
                                 ),
    "berry_bush": create_gather_template(uid="berry_bush",
                                 title="Куст с ягодами",
                                 message="Неподалеку расположился странный на вид кустарник.",
                                 description="Вы подходите к пышному кустарнику. " 
                                 "На его ветвях расположены ягоды неизвестного вам до этого вида.",
                                 loot_table=ITEM_COLLECTIONS["berry_bush"]
    ),

}

# ==================== ЛЕС ====================

OBJECTS["fallen_tree"] = LocationObjectTemplate(
    uid="fallen_tree",
    title="Поваленное дерево",
    description="Вы подходите к поваленному дереву. Его кора полностью покрылась мхом, а в некоторых местах " \
    "выросли трутовики.",
    message="Огромное поваленное дерево преграждает путь. Ствол покрыт мхом и грибами.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["fallen_tree_loot"], ctx["player"]),
    }
)

OBJECTS["strange_mushroom"] = LocationObjectTemplate(
    uid="strange_mushroom",
    title="Странные грибы",
    description="Крупные, ярко-красные грибы с большими белыми пятнами. Шляпка вывернута наружу - на мухомор не похоже.",
    message="Вы замечаете старый пень, на котором проросли странные грибы.",
    isinteractable=True,
    action_handler={
        "собрать": lambda ctx: get_loot(ITEM_COLLECTIONS["strange_mushroom"], ctx["player"]),
    }
)

OBJECTS["dense_bush"] = LocationObjectTemplate(
    uid="dense_bush",
    title="Густые заросли",
    description="Вы подошли к кустарнику. На его ветках расположились острые колючки - лучше туда не лезть.",
    message="Перед вами расположился очень густой кустарник. Через него почти не видно, что за ним находится.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: search_with_damage(ctx["player"], ITEM_COLLECTIONS["bush_loot"], chance=65)
    }
)


OBJECTS["old_tree_stump"] = LocationObjectTemplate(
    uid="old_tree_stump",
    title="Старый пень",
    description="Вы подходите к пню. В одной из его трещин, кажется, что-то есть.",
    message="Неподалеку стоит одинокий, старый пень с глубокими трещинами.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["jewelry"], ctx["player"], chance=30)
    }
)


OBJECTS["hidden_cache"] = LocationObjectTemplate(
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

OBJECTS["ancient_oak"] = LocationObjectTemplate(
    uid="ancient_oak",
    title="Древний дуб",
    description="",
    message="Неподалеку стоит огромный старый дуб, ствол которого в несколько обхватов. " \
    "Его крона полностью закрывает небо.",
    isinteractable=False
)

OBJECTS["mossy_rocks"] = LocationObjectTemplate(
    uid="mossy_rocks",
    title="Заросшие мхом валуны",
    description="",
    message="Вдалеке виднеются большие валуны, покрытые толстым слоем мха и лишайника.",
    isinteractable=False
)

OBJECTS["twisted_trees"] = LocationObjectTemplate(
    uid="twisted_trees",
    title="Искривлённые деревья",
    description="",
    message="Оглянувшись, вы замечаете несколько искривленных и скрученных деревьев.",
    isinteractable=False
)

OBJECTS["abandoned_campsite"] = LocationObjectTemplate(
    uid="abandoned_campsite",
    title="Заброшенная стоянка",
    description="",
    message="У одинокого дерева расположились остатки старого кострища, ржавый котелок и истлевшая палатка -"
    "здесь очень давно кто-то побывал.",
    isinteractable=False
)

OBJECTS["giant_roots"] = LocationObjectTemplate(
    uid="giant_roots",
    title="Гигантские корни",
    description="",
    message="Мощные корни деревьев вылезли на поверхность, образуя естественные арки и препятствия.",
    isinteractable=False
)

OBJECTS["faded_sign"] = LocationObjectTemplate(
    uid="faded_sign",
    title="Выцветшая табличка",
    description="",
    message="Вы видите старую, покосившуюся табличку с почти стёртой надписью.",
    isinteractable=False
)

# ==================== КУХНЯ ====================
OBJECTS["kitchen_table"] = LocationObjectTemplate(
    uid="kitchen_table",
    title="Кухонный стол",
    description="К стенке приставлен старый, деревянный стол. Он покрыт толстым слоем пыли.",
    message="К стенке приставлен старый, деревянный стол. Он покрыт толстым слоем пыли.",
)

OBJECTS["old_fridge"] = LocationObjectTemplate(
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


# ==================== СПАЛЬНЯ ====================
OBJECTS["collapsed_bed"] = LocationObjectTemplate(
    uid="collapsed_bed",
    title="Обвалившаяся кровать",
    description="Вы подходите к кровати.",
    message="К окну приставлена деревянная одноместная кровать с провалившимся матрасом.",
)

OBJECTS["old_wardrobe"] = LocationObjectTemplate(
    uid="old_wardrobe",
    title="Старый шкаф",
    description="Вы подходите к шкафу. Несмотря на размеры, кажется, внутри ничего не осталось.",
    message="У стены стоит большой, платяной шкаф с разбитым зеркалом.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["wardrobe_loot"], ctx["player"]),
    }
)

# ==================== ПОДВАЛ ====================
OBJECTS["old_boxes"] = LocationObjectTemplate(
    uid="old_boxes",
    title="Старые картонные коробки",
    description="Вы приближаетесь к куче коробок. Картон полностью пропитался влагой.",
    message="В углу стоит гора потрепанных картонных коробок.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["basement_loot"], ctx["player"])
    }
)

OBJECTS["tools"] = LocationObjectTemplate(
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

OBJECTS["rusted_car"] = LocationObjectTemplate(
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

OBJECTS["vending_machine"] = LocationObjectTemplate(
    uid="vending_machine",
    title="Торговый автомат",
    description="Вокруг автомата лежит битое стекло от панели. Внутри - " \
    "пустые упаковки от чипсов, батончиков и прочих закусок.",
    message="Вы замечаете разбитый торговый автомат.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["vending_loot"], ctx["player"]),
    }
)

OBJECTS["overturned_trash"] = LocationObjectTemplate(
    uid="overturned_trash",
    title="Перевернутый мусорный контейнер",
    description="От мусорного контейнера, как и ожидалось, несет помоями.",
    message="Неподалеку расположился перевернутый мусорный контейнер.",
    isinteractable=True,
    action_handler={
        "обыскать": lambda ctx: get_loot(ITEM_COLLECTIONS["garbage_loot"], ctx["player"], chance=50)
    }
)






EVENTS = {
    "default": NothingEventFactory("ОШИБКА: Событие отсутствует или неправильно введен ключ"),
    "loot": LootEventFactory("Вы находите что-то интересное на земле."),

    "fight": FightEventFactory(),

    "leaf_noise": NothingEventFactory(
                    "Ветер задувает с северной стороны. " 
                    "Слышен беспокойный шелест листвы."),

    "rain_beginning": NothingEventFactory(
                        "Облака сверху начинают сгущаться " 
                        "и приобретать темно-серый оттенок. " 
                        "Скоро начнется дождь."),
  

    "crow_sound": NothingEventFactory(
                    "Внимание привлекает "
                    "гулкое карканье вороны где-то неподалеку."),

    "distant_howl": NothingEventFactory(
        "Вдалеке раздаётся протяжный вой."
    ),

    "sun_piercing": NothingEventFactory(
        "Сквозь густые кроны пробивается яркий луч солнца, освещая небольшой участок леса."
    ),

    "abandoned_backpack": LootEventFactory(
        "Среди кустов лежит старый потрёпанный рюкзак. Похоже, его бросили в спешке."
    ),

    "hidden_cache": LootEventFactory(
        "Вы замечаете подозрительно ровный холмик под листьями. Под ним — небольшой тайник."
    ),

    "tree_fall": NothingEventFactory(
        "С громким треском рядом с вами падает огромное дерево. Вы чудом успеваете отскочить."
    ),

    "strange_symbol": NothingEventFactory(
        "На коре большого дерева вырезан сложный символ. Он кажется свежим."
    ),
        
}






