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

        from .generators import generate_location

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
