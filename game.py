
from actions import Move, OpenInventory, UseItem, Run, Search
from combat import CombatManager
from locations.state import WorldState
from player import Player
from items.registry import ITEMS
from enum import Enum
from screen_manager import ScreenManager
from gamemessage import *
from colors import *
from save_manager import SaveManager



# ========================================== STATE ==============================================

class ExploreState:

    def __init__(self, game):
        self.game = game

    
    def handle(self, text):
        result = []

        location = self.game.player.location
        player = self.game.player

        # перемещение между локациями
        if text in location.exits:
            move_action = Move()
            return move_action.execute(player, text, self.game.build_context())
        
        if text == "осмотреться":
            return describe_location(location)
        
        elif text == "инвентарь":
            open_inventory_action = OpenInventory()
            return open_inventory_action.execute(player, None, self.game.build_context())
        
        elif text == "экипировка":
            self.game.prevstate = self.game.state
            self.game.change_state("equipment")
            return result
        
        # ПЕРЕДЕЛАТЬ 
        elif ((text == "обыскать")
            and (not location.search_data["is_searched"])):
            result.append(Search().execute(player, None, self.game.build_context()))

            return result
        
        elif text in [loc_obj.uid for loc_obj in location.objects]:

            for obj in location.objects:
                if obj.uid == text:
                    self.game.current_object = obj
                    break
                
            if not self.game.current_object:
                return simple_wrap_in_gamemessage("ОШИБКА: Объект не найден.")
            
            self.game.change_state("preview")
            result.append(simple_wrap_in_gamemessage(self.game.current_object.description))

            return result
        
        return result




class EventState:

    def __init__(self, game):
        self.game = game


    def handle(self, text):

        result = []

        if not self.game.current_event:
            self.game.change_state("explore")
            return "Ошибка события."

        def append_event_output(output):
            if isinstance(output, list):
                for item in output:
                    append_event_output(item)
                return
            if isinstance(output, str):
                result.append(simple_wrap_in_gamemessage(output))
                return
            result.append(output)

        if text is None:
            event_data = self.game.current_event.start(self.game.build_context())

            if isinstance(event_data, dict):
                event_text = event_data.get("text", "")
                if isinstance(event_text, list):
                    append_event_output(event_text)
                else:
                    result.append(simple_wrap_in_gamemessage(event_text, bold=True))

                next_state = event_data.get("next_state")

                if next_state:
                    self.game.change_state(next_state)
                    return result

                event_handle_text = self.game.current_event.handle(text, self.game.build_context())
                append_event_output(event_handle_text)
                self.game.current_event = None
                self.game.change_state("explore")

                return result

            else:
                event_text = str(event_data)
                result.append(simple_wrap_in_gamemessage(event_text, bold=True))
                self.game.change_state("explore")

                return result

        event_handle_text = self.game.current_event.handle(text, self.game.build_context())
        append_event_output(event_handle_text)

        if isinstance(event_handle_text, str) and event_handle_text.lower().startswith("неизвест"):
            followup = self.game.current_event.start(self.game.build_context())

            if isinstance(followup, dict):
                followup_text = followup.get("text", "")
                if isinstance(followup_text, list):
                    append_event_output(followup_text)
                else:
                    result.append(simple_wrap_in_gamemessage(followup_text))
                return result
            
            result.append(simple_wrap_in_gamemessage(str(followup)))

        self.game.current_event = None
        self.game.change_state("explore")

        return result
    



class CombatState:

    def __init__(self, game):
        self.game = game


    def handle(self, text):
        return self.game.combat.handle_turn(text)
    



class PreCombatState:

    def __init__(self, game):
        self.game = game


    def handle(self, text):
        if text == "ждать":
            result = self.game.current_event.handle(text, self.game.build_context())

            return result
        
        elif text == "бежать":
            result = Run().execute(self.game.player, None, self.game.build_context())

            return result
        
        else:
            return "Неизвестное действие"
        


class InventoryState:

    def __init__(self, game):
        self.game = game


    def handle(self, text):
        result = []

        if text == "назад":
            self.game.change_state(self.game.prevstate.value)
            self.game.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы закрыли инвентарь.", color=SYSTEM))

            return result




class EquipmentState:

    def __init__(self, game):
        self.game = game

    def handle(self, text):
        result = []

        if text == "назад":
            self.game.change_state("explore")
            self.game.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы перестали себя осматривать."))
            
            return result
        



class PreviewState:

    def __init__(self, game):
        self.game = game

    def handle(self, text):
        result = []

        if text == "назад":
            self.game.change_state("explore")
            self.game.current_object = None
            result.append(simple_wrap_in_gamemessage("Вы вернулись на исходную.", color=SYSTEM))

            return result

        action_result = self.game.current_object.interact(text, self.game.build_context())

        if action_result:
           self.game.current_object.used_once = True

        if isinstance(action_result, dict):
            if action_result["type"] == "message":
                result.append(simple_wrap_in_gamemessage(action_result["text"], color=SYSTEM))
            
        else:
            result.append(action_result)

        if self.game.current_object.isdisposable:
            self.game.change_state("explore")
         
        return result



# ====================================== GAME (ОСНОВНОЙ МЕХАНИЗМ) ===================================


class GameState(Enum):
    EXPLORE = "explore"
    COMBAT = "combat"
    PRECOMBAT = "precombat"
    EVENT = "event"
    INVENTORY = "inventory"
    EQUIPMENT = "equipment"
    PREVIEW = "preview"
    GAME_OVER = "game_over"



class Game:
    def __init__(self, player):
        self.player = player
        self.state = GameState.EXPLORE 
        self.states_handler = {
            "explore": ExploreState(self),
            "inventory": InventoryState(self),
            "equipment": EquipmentState(self),
            "precombat": PreCombatState(self),
            "combat": CombatState(self),
            "event": EventState(self),
            "preview": PreviewState(self)
        }
        self.screen_manager = ScreenManager()
        self.prevstate = None
        self.selected_item = None
        self.current_enemy = None
        self.current_object = None
        self.combat = None
        self.current_event = None
        self.active_locations = {} 
        self.last_visited = []
        self.save_manager = SaveManager(self)
        self.world = WorldState()
        self.log = []
        self._cached_log_lines = []
        self._log_dirty = True
        self.typewriter = None
        self.scroll_offset = 0
        self.running = False
        self.game_started = False

    

    def start_new_game(self):

        # ИНИЦИАЛИЗИРУЕМ НАЧАЛЬНЫЕ ОБЪЕКТЫ
        inventory = self.player.inventory

        inventory.add_item("small_medkit", 3)

        start_weapon = ITEMS.get("test_weapon").create()
        start_wear = ITEMS.get("survivor_clothing").create()

        self.player.equipment.equip(start_weapon, self.player)
        self.player.equipment.equip(start_wear, self.player)


        # ВЫВОДИМ НАЧАЛЬНЫЕ СООБЩЕНИЯ
        normalized_messages = describe_location(self.player.location)

        for msg in normalized_messages:
            self.typewriter.add(msg)
    

    def save_game(self, slot=1):
        return self.save_manager.save_game(slot)


    def load_game(self, slot=1):
        return self.save_manager.load_game(slot)
    

    def build_context(self):
        return {
            "player": self.player,
            "location": self.player.location,
            "enemy": self.current_enemy,
            "game": self
        }
    


    def process_input(self, text):
        text = text.strip().lower()

        result = self.states_handler[self.state.value].handle(text)
        
        return result


    
    def change_state(self, state_name):

        #self.current_state.on_exit()

        self.state = GameState(state_name)

        self.screen_manager.set_screen(state_name)
    


    def pick_event(self, event_factory):
      
        return event_factory.create(self.build_context())



    
    def enter_location(self, location):
        result = []
        if isinstance(location, str):
            location = self.active_locations.get(location)

        if location is None:
            return [simple_wrap_in_gamemessage("Ошибка перехода: не удалось определить локацию.", color=WARNING)]
        print(self.player.location.location_type.key)
        print(self.player.location.location_type.exit_templates)
        print(self.player.location.exits)

        self.current_event = None
        self.world.danger_level += 1
        self.world.depth += 1

        # СОХРАНЯЕМ ID ТЕКУЩЕЙ ПОСТРОЙКИ И ВСЕХ ЕЕ ВНУТРЕННИХ ЧАСТЕЙ (СГЕНЕРИРОВАННЫХ)
        if location.building_id:
            if location.building_id not in self.active_locations:
                self.active_locations[location.building_id] = []
            if location not in self.active_locations[location.building_id]:
                self.active_locations[location.building_id].append(location)
        else:
            preserved_buildings = {
                key: value
                for key, value in self.active_locations.items()
                if isinstance(value, list)
            }
            self.active_locations = preserved_buildings
            self.active_locations[location.uid] = location
        print("ACTIVE_LOC:", self.active_locations)

        # СОХРАНЯЕМ ID ПОСЛЕДНИХ 8 ВНЕШНИХ ЛОКАЦИЙ (ЗАЧЕМ?)
        if not location.is_interior:
            if location.uid not in self.last_visited:
                self.last_visited.append(location.uid)
                if len(self.last_visited) > 8:        
                    self.last_visited.pop(0)

        # АВТОСОХРАНЕНИЕ
        if self.world.depth % 5 == 0:
            self.save_game()
       
        # ВЫБОР СОБЫТИЯ
        if location.events:
            event = self.pick_event(location.events)
            self.current_event = event
            location.events = None
            self.change_state("explore")

        # ОПИСАНИЕ ПРИ ВХОДЕ В ЛОКАЦИЮ
        result.extend(describe_location(location))

        # ОБРАБАТЫВАЕМ ЕСЛИ ЕСТЬ ИВЕНТ
        if self.current_event:
            result.extend(self.states_handler["event"].handle(None))
            

        return result

    

    def move(self, direction):

        result = []

        loc = self.player.location

        self.change_state("explore")
        
        next_loc = loc.resolve_exit(direction, self.world)

        self.player.location = next_loc

        effects_start_text = self.player.process_effect_start()

        cleanup_text = self.player.cleanup_effects()

        result.append(self.enter_location(next_loc))

        if effects_start_text:
            result.append(effects_start_text)

        if cleanup_text:
            result.append(cleanup_text)

        # ДОБАВИТЬ ПРОВЕРКУ НА СМЕРТЬ ПОСЛЕ ПРОКА ЭФФЕКТОВ

        return result
    




    def open_inventory(self):
        self.prevstate = self.state
        self.change_state("inventory")

        return [simple_wrap_in_gamemessage("Вы открыли инвентарь.", color=SYSTEM)]


        

    def use_item(self, item=None):
        result = []

        if item is None:
            item = self.selected_item

        use_item_message = UseItem().execute(self.player, item, self.build_context())

        result.append(use_item_message)

        self.selected_item = None

        if self.prevstate == GameState.COMBAT:
            result.extend(self.handle_combat("__skip__"))

            if self.current_enemy:
                self.change_state(self.prevstate.value)
                self.prevstate = None

        else:
            self.change_state(self.prevstate.value)
            self.prevstate = None

        return result
    

    
    def remove_item(self, item):
        result = []

        if item is None:
            item = self.selected_item

        remove_item_message = self.player.inventory.remove_item(item.name, all=True)

        result.append(remove_item_message)

        self.selected_item = None

        self.change_state(self.prevstate.value)
        self.prevstate = None

        return result




    def unequip_current_item(self, selected_index):

        equipment_keys = {0: "helmet", 1: "body", 2: "weapon"}
        result = self.player.equipment.unequip(equipment_keys[selected_index], self.player)

        self.change_state("explore")
        
        return result




    def enter_combat(self, enemy):

        enemy.scale_enemy(self.world.danger_level)

        self.current_enemy = enemy

        self.change_state("combat")

        self.player.in_fight = True

        self.combat = CombatManager(
            self,
            self.player,
            enemy
        )

        return self.combat.start()
    

# ====================================== HELPER METHODS =========================================

def describe_location(location):
        result = []

        result.append(simple_wrap_in_gamemessage(location.description, bold=True, char_delay=FAST_TEXT))

        for obj in location.objects:
            result.append(simple_wrap_in_gamemessage(obj.message, delay=200))

        return result



