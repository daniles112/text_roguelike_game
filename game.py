
from actions import Move, OpenInventory, UseItem, Run
from combat import CombatManager
from data import WorldGenerator, WorldState, LOCATION_TEMPLATES
from random import choices
from enum import Enum
from states_handler import CombatState, PreCombatState, InventoryState, EquipmentState, ExploreState, EventState
from gamemessage import *
from colors import *




class GameState(Enum):
    EXPLORE = "explore"
    COMBAT = "combat"
    PRECOMBAT = "precombat"
    EVENT = "event"
    INVENTORY = "inventory"
    EQUIPMENT = "equipment"
    GAME_OVER = "game_over"


# основной класс-обработчик. принимает команду, производит действие и выводит результат
class Game:
    def __init__(self, player):
        self.player = player
        self.state = GameState.EXPLORE 
        self.states = {
            "explore": ExploreState(self),
            "inventory": InventoryState(self),
            "equipment": EquipmentState(self),
            "precombat": PreCombatState(self),
            "combat": CombatState(self),
            "event": EventState(self)
        }
        self.current_state = self.states["explore"]
        self.prevstate = None
        self.selected_item = None
        self.current_enemy = None
        self.combat = None
        self.current_event = None 
        self.visited_locations = set() 
        self.generator = WorldGenerator(LOCATION_TEMPLATES)
        self.world = WorldState()
        self.log = []
        self._cached_log_lines = []
        self._log_dirty = True
        self.typewriter = None
        self.scroll_offset = 0
        self.running = False


    def start(self):
        result = []

        location = self.player.location
        result.append(simple_wrap_in_gamemessage(location.enter_message, bold=True))

        return result
    
    
    def process_input(self, text):

        text = text.strip().lower()
    
        if self.state == GameState.EXPLORE:
            return self.handle_explore(text)
        elif self.state == GameState.COMBAT:
            return self.handle_combat(text)
        elif self.state == GameState.PRECOMBAT:
            return self.handle_precombat(text)
        elif self.state == GameState.EVENT:
            return self.handle_event(text)
        elif self.state == GameState.INVENTORY:
            return self.handle_inventory(text)
        elif self.state == GameState.EQUIPMENT:
            return self.handle_equipment(text)
        elif self.state == GameState.GAME_OVER:
            return "Игра окончена. Вы погибли."

        
    def build_context(self):
        return {
            "player": self.player,
            "location": self.player.location,
            "enemy": self.current_enemy,
            "game": self
        }
    

    def change_state(self, state_name):

        #self.current_state.on_exit()

        self.current_state = self.states[state_name]

        self.state = GameState(state_name)

        self.current_state.on_enter()
    

    def pick_event(self, event_factories):
        factories = []
        weights = []

        for factory, weight in event_factories:
            factories.append(factory)
            weights.append(weight)

        chosen = choices(factories, weights)[0]
        return chosen.create(self.build_context())



    def handle_event(self, text):
        result = []

        if not self.current_event:
            self.change_state("explore")
            return "Ошибка события."
        
        context = self.build_context()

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
            event_data = self.current_event.start(context)

            if isinstance(event_data, dict):
                event_text = event_data.get("text", "")
                if isinstance(event_text, list):
                    append_event_output(event_text)
                else:
                    result.append(simple_wrap_in_gamemessage(event_text, bold=True))

                next_state = event_data.get("next_state")

                if next_state:
                    self.change_state(next_state)
                    return result

                event_handle_text = self.current_event.handle(text, context)
                append_event_output(event_handle_text)
                self.current_event = None
                self.change_state("explore")

                return result

            else:
                event_text = str(event_data)
                result.append(simple_wrap_in_gamemessage(event_text, bold=True))
                self.change_state("explore")

                return result

        event_handle_text = self.current_event.handle(text, context)
        append_event_output(event_handle_text)

        if isinstance(event_handle_text, str) and event_handle_text.lower().startswith("неизвест"):
            followup = self.current_event.start(context)

            if isinstance(followup, dict):
                followup_text = followup.get("text", "")
                if isinstance(followup_text, list):
                    append_event_output(followup_text)
                else:
                    result.append(simple_wrap_in_gamemessage(followup_text))
                return result
            
            result.append(simple_wrap_in_gamemessage(str(followup)))

        self.current_event = None
        self.change_state("explore")

        return result
  
    
        
    def handle_combat(self, text):
        return self.combat.handle_turn(text)
    
    


    def handle_explore(self, text):
        result = []

        location = self.player.location

        # перемещение между локациями
        if text in location.next_locations:
            move_action = Move()
            return move_action.execute(self.player, text, self.build_context())
        
        if text == "осмотреться":
            return self.describe_location()
        
        elif text == "инвентарь":
            open_inventory_action = OpenInventory()
            return open_inventory_action.execute(self.player, None, self.build_context())
        
        elif text == "экипировка":
            self.prevstate = self.state
            self.change_state("equipment")
            return result
        
        elif ((text == "обыскать") 
            and ("обыскать" in location.actions) 
            and (not location.search_data["searched"])):
            result.append(location.actions["обыскать"].execute(self.player, None, self.build_context()))

            return result
        
        return result
    
    
    def enter_location(self, location):
        result = []

        self.current_event = None
        self.world.danger_level += 1

        self.generator.last_location.append(location.key)

        if location not in self.visited_locations:
            self.visited_locations.add(location)
       
        event = self.pick_event(location.events_pool)
        self.current_event = event
        self.change_state("explore")

        result.append(simple_wrap_in_gamemessage(location.enter_message, bold=True, char_delay=FAST_TEXT))
        result.extend(self.handle_event(None))

        return result
    

    def move(self, direction):

        result = []

        loc = self.player.location

        self.change_state("explore")
        
        next_loc = loc.resolve_exit(direction, self.generator)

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
    


    def handle_precombat(self, text):
        if text == "ждать":
            result = self.current_event.handle(text, self.build_context())

            return result
        
        elif text == "бежать":
            result = Run().execute(self.player, None, self.build_context())

            return result
        
        else:
            return "Неизвестное действие"
        

    def handle_inventory(self, text):
        result = []

        if text == "назад":
            self.change_state(self.prevstate.value)
            self.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы закрыли инвентарь.", color=SYSTEM))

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



    def handle_equipment(self, text):
        result = []

        if text == "назад":
            self.change_state("explore")
            self.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы перестали себя осматривать."))
            
            return result
        
        
    """
    def get_available_actions(self):
        location = self.player.location
        actions = []

        actions.append("осмотреться") 
        actions.append("инвентарь")
        actions.append("экипировка")

        if "обыскать" in location.actions and not location.search_data["searched"]:
            actions.append("обыскать")

        if location.next_locations:
            moves = ", ".join(location.next_locations.keys()) # собираем список из соседних локаций
            actions.append(f"перейти: {moves}")

        return simple_wrap_in_gamemessage("Доступные действия:\n" + "\n".join(actions))
    """
    
    def describe_location(self):
        result = []

        location = self.player.location

        result.append(simple_wrap_in_gamemessage(location.desk, bold=True, char_delay=FAST_TEXT))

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
    
