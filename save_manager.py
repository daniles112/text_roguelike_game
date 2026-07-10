import json
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from player import Player



class SaveManager:
    """КЛАСС ДЛЯ РАБОТЫ С СОХРАНЕНИЯМИ ИГРЫ"""

    def __init__(self, game):
        self.game = game
        self.save_folder = Path("saves")
        self.save_folder.mkdir(exist_ok=True)

    
    def get_save_path(self, slot: int) -> Path:
        return self.save_folder / f"save_{slot}.json" 
    

    def has_save(self, slot: int = 1) -> bool:
        filepath = self.get_save_path(slot)
        return filepath.exists()
    

    def save_game(self, slot: int = 1, save_name: str = None):

        if save_name is None:
            save_name = f"save_{slot}"

        locations_state = {}
        
        # Сохраняем все активные локации
        for active_loc in self.game.active_locations.values():    
            if isinstance(active_loc, Iterable):
                for loc in active_loc:
                    locations_state[loc.uid] = loc.to_dict()

            else:
                locations_state[active_loc.uid] = active_loc.to_dict()   


        save_data = {
            "meta": {
                "slot": slot,
                "name": save_name,
                "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "player_name": self.game.player.name,
                "world_depth": getattr(self.game.world, 'depth', 0),
            },
            "player": self.game.player.to_dict(),
            "world": {
                "depth": getattr(self.game.world, 'depth', 0),
                "danger_level": getattr(self.game.world, 'danger_level', 0),
                "biome": getattr(self.game.world, "current_biome"),
                "district": getattr(self.game.world, "current_district"),
            },
            "state": self.game.state.value,
            #"log": self.game.log,
            "current_location_uid": self.game.player.location.uid,
            "locations_state": locations_state
            
        }

        filepath = self.get_save_path(slot)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)

            print(f"Игра сохранена в слот {slot}")

            return True
        
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            
            return False
        
    

    def load_game(self, slot=1):
        filepath = self.get_save_path(slot)

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            return False
        
        # Восстанавливаем состояние мира
        self.game.world.depth = data.get("world", {}).get("depth", 0)
        self.game.world.danger_level = data.get("world", {}).get("danger_level", 0)
        self.game.world.current_biome = data.get("world", {}).get("biome", "normal")
        self.game.world.current_district = data.get("world", {}).get("district", "forest")

        # Восстанавливаем активные локации
        flat_locations = {}

        from locations.models import Location

        for uid, loc_data in data.get("locations_state", {}).items():
            loc = Location.from_dict(loc_data, self.game)
            if loc:
                flat_locations[uid] = loc

        # Восстанавливаем связи между локациями по UID
        for location in flat_locations.values():
            location.restore_links(flat_locations)

        # Восстанавливаем структуру active_locations в том виде, в котором игра её использует
        active_locations = {}
        for location in flat_locations.values():
            if location.building_id:
                if location.building_id not in active_locations:
                    active_locations[location.building_id] = []
                active_locations[location.building_id].append(location)
            else:
                active_locations[location.uid] = location

        # Восстанавливаем текущую локацию
        current_uid = data.get("current_location_uid")
        current_location = flat_locations.get(current_uid)

        player = Player.from_dict(data.get("player", {}), current_location)

        self.game.player = player
        self.game.active_locations = active_locations
        #self.game.log = data.get("log", [])
        self.game.change_state(data.get("state", "explore"))

        print(player.location.location_type.key)
        print(player.location.location_type.exit_templates)
        print(player.location.exits)

        return True

