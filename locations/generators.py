from random import choices, choice, randint
from .models import Exit, Location
from .data.location_types import LOCATION_TYPES, DISTRICT_LOCATION_TYPES
from .registry import OBJECTS
from .registry import EVENTS
from .registry import BIOMES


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
    biome = BIOMES.get(state.current_biome)

    if parent and parent.building_id:
        # Если мы уже внутри здания — используем тот же building_id
        building_id = parent.building_id
    elif forced_interior:
        building_id = f"bld_{randint(10000,99999)}"
    else:
        building_id = None

    if preferred_location_key and preferred_location_key in LOCATION_TYPES.keys():
        location_type = LOCATION_TYPES.get(preferred_location_key)
    else:
        location_type_key = choice(DISTRICT_LOCATION_TYPES[district])
        location_type = LOCATION_TYPES.get(location_type_key)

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

        current_object_template = OBJECTS.get(selected_key)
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

    current_event = EVENTS.get(selected_key)
   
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





start_loc = Location(
    uid="loc_003",
    name="Лесополоса",
    district="forest",
    location_type="forest_belt",
    biome="normal",
    description="Густая, засеянная хвойными видами деревьев, лесополоса. "
    "Слева находится заброшенная трасса.",
    exits=generate_exits("forest_belt", "normal", 1),
    objects=[],
    events=[],
    enemy_pool=[],
    loot_pool=[]
)

