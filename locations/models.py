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
                exit_obj.target_uid = getattr(self.parent_location, "uid", None)
                return self.parent_location
            else:
                return self

        target_type = exit_obj.exit_type
        forced_interior = target_type in ["house_interior", "house_kitchen", "house_bedroom", "basement", "room"]

        preferred_location_key = target_type if target_type != "normal" else None

        from .generators import generate_location

        new_location = generate_location(
            state=state,
            parent=self,
            forced_interior=forced_interior,
            preferred_location_key=preferred_location_key
        )

        exit_obj.target = new_location
        exit_obj.target_uid = getattr(new_location, "uid", None)

        back_key = "назад" if new_location.is_interior else "выйти"
        if back_key in new_location.exits:
            new_location.exits[back_key].target = self
            new_location.exits[back_key].target_uid = getattr(self, "uid", None)
    
        return new_location
    

    
    def to_dict(self):
        """Преобразование локации в словарь для json"""

        return {
            "uid": self.uid,
            "name": self.name,
            "district": self.district,
            "location_type": self.location_type.key,
            "biome": self.biome.key,
            "description": self.description,
            "exits": {direction: {
                "direction": exit_obj.direction,
                "exit_type": exit_obj.exit_type,
                "target_uid": getattr(exit_obj, "target_uid", None) or (exit_obj.target.uid if exit_obj.target else None),
                "description": exit_obj.description,
                "is_locked": exit_obj.is_locked,
                "required_key": exit_obj.required_key,
                "can_be_generated": exit_obj.can_be_generated
            } for direction, exit_obj in self.exits.items()},
            "objects": [obj.to_dict() for obj in (self.objects or [])],
            "events": self.events.key if self.events else None, # пока что events - не список, а конкретный template
            "enemy_pool": self.enemy_pool,
            "loot_pool": self.loot_pool,
            "search_data": self.search_data,
            "is_interior": self.is_interior,
            "building_id": self.building_id,
            "is_building_entrance": self.is_building_entrance,
            "parent_location_uid": self.parent_location.uid if self.parent_location else None
        }

    
    @classmethod
    def from_dict(cls, data, game):
        """Восстановление локации из словаря"""

        from .registry import LOCATION_TYPES, BIOMES
        from .generators import generate_location

        location = generate_location(
            state=game.world,
            parent=None,
            forced_interior=data.get("is_interior", False)
        )

        location.uid = data["uid"]
        location.name = data["name"]
        location.district = data["district"]
        location_type_key = data["location_type"]
        location.location_type = LOCATION_TYPES.get(location_type_key)
        biome_key = data["biome"]
        location.biome = BIOMES.get(biome_key)
        location.description = data["description"]

        exits = {}
        for direction, exit_data in data["exits"].items():
                target_uid = exit_data.get("target_uid")
                exits[direction] = Exit(
                    direction=exit_data["direction"],
                    exit_type=exit_data["exit_type"],
                    target=None,
                    description=exit_data["description"],
                    is_locked=exit_data["is_locked"],
                    required_key=exit_data["required_key"],
                    can_be_generated=exit_data.get("can_be_generated", True),
                    target_uid=target_uid
                )

        location.exits = exits

        objects = []
        for obj_data in data["objects"]:
            obj = LocationObject.from_dict(obj_data)
            objects.append(obj)

        location.objects = objects

        from .registry import EVENTS
        events = (EVENTS.get(data["events"]))

        location.events = events

        location.enemy_pool = data["enemy_pool"]
        location.loot_pool = data["loot_pool"]
        location.search_data = data.get("search_data", {"searchable": False, "is_searched": False})
        location.is_interior = data.get("is_interior", False)
        location.building_id = data.get("building_id")
        location.is_building_entrance = data.get("is_building_entrance", False)

        location.parent_uid = data.get("parent_location_uid")
        
        return location


    def restore_links(self, active_locations):
        """Восстановление ссылок на родительские локации и цели выходов"""
        parent_uid = getattr(self, "parent_uid", None) or getattr(self, "parent_location_uid", None)

        if parent_uid:
            self.parent_location = active_locations.get(parent_uid)
        elif self.parent_location and isinstance(self.parent_location, str):
            self.parent_location = active_locations.get(self.parent_location)

        for exit_obj in self.exits.values():
            target_uid = getattr(exit_obj, "target_uid", None)

            if target_uid:
                resolved_target = active_locations.get(target_uid)
                if resolved_target is not None:
                    exit_obj.target = resolved_target
                    exit_obj.target_uid = target_uid
                elif exit_obj.exit_type == "building_exit" and self.parent_location is not None:
                    exit_obj.target = self.parent_location
                    exit_obj.target_uid = getattr(self.parent_location, "uid", None)
            elif isinstance(exit_obj.target, str):
                resolved_target = active_locations.get(exit_obj.target)
                if resolved_target is not None:
                    exit_obj.target = resolved_target
                    exit_obj.target_uid = getattr(resolved_target, "uid", None)
                elif exit_obj.exit_type == "building_exit" and self.parent_location is not None:
                    exit_obj.target = self.parent_location
                    exit_obj.target_uid = getattr(self.parent_location, "uid", None)
            elif exit_obj.target is None and exit_obj.exit_type == "building_exit" and self.parent_location is not None:
                exit_obj.target = self.parent_location
                exit_obj.target_uid = getattr(self.parent_location, "uid", None)

        if self.parent_location is None:
            back_exit = self.exits.get("назад") or self.exits.get("выйти")
            if back_exit is not None:
                if getattr(back_exit, "target_uid", None):
                    self.parent_location = active_locations.get(back_exit.target_uid)
                elif isinstance(back_exit.target, Location):
                    self.parent_location = back_exit.target
                if self.parent_location is not None:
                    self.parent_uid = getattr(self.parent_location, "uid", None)

        if self.parent_location is not None and not self.building_id:
            self.building_id = getattr(self.parent_location, "building_id", None)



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
    target_uid: Optional[str] = None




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
    


    def to_dict(self):
        "Объект в словарь"
        return {
            "uid": self.uid,
            "used_once": self.used_once
        }


    @classmethod
    def from_dict(cls, data):
        "Объект из словаря"

        from .registry import OBJECTS

        location_template = OBJECTS.get(data["uid"])

        if not location_template:
            raise ValueError(f"location_template with uid '{data['uid']}' not found")
        
        location_object = location_template.create()

        location_object.used_once = data.get("used_once", False)

        return location_object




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


