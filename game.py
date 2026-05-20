
from actions import Move, OpenInventory, UseItem, Run
from combat import CombatManager
from data import WorldGenerator, WorldState, LOCATION_TEMPLATES
from items import EquipItem, Weapon
from random import choice, choices
from enum import Enum
from UI import Colors, color_text, print_colored, simple_wrap_in_gamemessage




class GameState(Enum):
    EXPLORE = "explore"
    COMBAT = "combat"
    PRECOMBAT = "precombat"
    EVENT = "event"
    INVENTORY = "inventory"
    EQUIPMENT = "equipment"
    ITEM_VIEW = "item_view"
    GAME_OVER = "game_over"


# основной класс-обработчик. принимает команду, производит действие и выводит результат
class Game:
    def __init__(self, player):
        self.player = player
        self.state = GameState.EXPLORE 
        self.prevstate = None
        self.selected_item = None
        self.current_enemy = None
        self.combat = None
        self.current_event = None 
        self.visited_locations = set() 
        self.generator = WorldGenerator(LOCATION_TEMPLATES)
        self.world = WorldState()


    def start(self):
        result = []

        location = self.player.location
        result.append(simple_wrap_in_gamemessage(location.enter_message, bold=True))
        result.append(self.get_available_actions())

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
        elif self.state == GameState.ITEM_VIEW:
            return self.handle_item_view(text)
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
            self.state = GameState.EXPLORE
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
                    self.state = GameState(next_state)
                    return result

                event_handle_text = self.current_event.handle(text, context)
                append_event_output(event_handle_text)
                self.current_event = None
                self.state = GameState.EXPLORE
                result.append(self.get_available_actions())
                return result

            else:
                event_text = str(event_data)
                result.append(simple_wrap_in_gamemessage(event_text, bold=True))
                self.state = GameState.EXPLORE
                result.append(self.get_available_actions())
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
        self.state = GameState.EXPLORE

        result.append(self.get_available_actions())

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
            self.state = GameState.EQUIPMENT
            result.append(self.player.equipment.display(self.player))
            result.append(simple_wrap_in_gamemessage("""Введите "назад" или название слота."""))
            return result
        
        elif ((text == "обыскать") 
            and ("обыскать" in location.actions) 
            and (not location.search_data["searched"])):
            result.append(location.actions["обыскать"].execute(self.player, None, self.build_context()))
            result.append(self.get_available_actions())
            return result
        
        return "Неизвестное действие"
    
    
    def enter_location(self, location):
        result = []

        self.current_event = None
        self.world.danger_level += 1

        self.generator.last_location.append(location.key)

        if location not in self.visited_locations:
            self.visited_locations.add(location)
       
        event = self.pick_event(location.events_pool)
        self.current_event = event
        self.state = GameState.EVENT

        result.append(simple_wrap_in_gamemessage(location.enter_message, bold=True))
        result.extend(self.handle_event(None))

        return result
    

    def move(self, direction):
        loc = self.player.location

        self.state = GameState.EXPLORE
        
        next_loc = loc.resolve_exit(direction, self.generator)

        self.player.location = next_loc

        return self.enter_location(next_loc)
    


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
            self.state = self.prevstate
            self.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы закрыли инвентарь."))

            if self.state == GameState.EXPLORE:
                available_actions = self.get_available_actions()
            elif self.state == GameState.COMBAT:
                available_actions = self.player.get_available_actions()
            else:
                available_actions = self.get_available_actions()
            
            result.append(available_actions)
            return result
        
        item = self.player.inventory.get_item_by_name(text)

        if not item:
            return "Неизвестный предмет"
        
        
        self.selected_item = item
        self.state = GameState.ITEM_VIEW

        return self.show_item(self.selected_item)


    def handle_item_view(self, text):
        result = []

        if self.prevstate == GameState.EQUIPMENT:
            equipment = self.player.equipment
            if text == "назад":
                self.state = self.prevstate
                self.selected_item = None
                result.append(equipment.display(self.player))
                result.append(simple_wrap_in_gamemessage("""Введите "назад" или название слота."""))
                return result

            elif text == "снять":
                if not self.selected_item:
                    return "Ошибка: предмет не выбран."
                
                slot = equipment.get_slot_by_item(self.selected_item)

                if not slot:
                    return "Этот предмет не надет или произошла ошибка."
                
                result.extend(equipment.unequip(slot, self.player))
                self.state = GameState.EQUIPMENT
                self.selected_item = None
                result.append(equipment.display(self.player))
                result.append(simple_wrap_in_gamemessage("""Введите "назад" или название слота."""))

                return result
            
            else:
                return "Неизвестное действие"

        else:
            if text == "назад":
                self.state = GameState.INVENTORY
                self.selected_item = None
                return self.show_inventory()
        
            elif text in ["использовать", "надеть", "взять"]:
                use_item_message = UseItem().execute(self.player, self.selected_item, self.build_context())
                result.append(use_item_message)
                self.selected_item = None

                self.state = self.prevstate
                self.prevstate = None

                if self.state == GameState.COMBAT:
                    result.extend(self.handle_combat("__skip__"))
                    return result
                else:
                    available_actions = self.get_available_actions()
                    result.append(available_actions)
                    return result 


            elif text == "выбросить":
                remove_item_text = self.player.inventory.remove_item(self.selected_item.name, all=True)
                result.append(remove_item_text)
                self.state = GameState.INVENTORY
                self.selected_item = None
                result.extend(self.show_inventory())
                return result

            else:
                return "Неизвестное действие"
    

    def show_item(self, item):
        result = []
        item_text = ""

        if self.prevstate == GameState.EQUIPMENT:
            item_text = "\nДействия:\nСнять\nНазад"
        elif isinstance(item, Weapon):
            item_text = "\nДействия:\nВзять\nНазад\nВыбросить"
        elif isinstance(item, EquipItem):
            item_text = "\nДействия:\nНадеть\nНазад\nВыбросить"
        elif item:
            item_text = "\nДействия:\nИспользовать\nНазад\nВыбросить"
        
        if item_text:
            result.append(item.show_item())
            result.append(simple_wrap_in_gamemessage(item_text))

            return result
        
        return "Пусто."

 
    

    def handle_equipment(self, text):
        result = []

        if text == "назад":
            self.state = GameState.EXPLORE
            self.prevstate = None
            result.append(simple_wrap_in_gamemessage("Вы перестали себя осматривать."))
            result.append(self.get_available_actions())

            return result
        
        slot = text.lower()

        correct_slots = {"голова": "helmet", "одежда": "body", "оружие": "weapon"}

        if slot not in correct_slots.keys():
            return "Ошибка ввода."
        
        
        self.selected_item = self.player.equipment.slots[correct_slots[slot]]
        self.prevstate = self.state
        self.state = GameState.ITEM_VIEW

        if self.selected_item:
            result = self.show_item(self.selected_item)
        else:
            result = "Пусто."
            self.state = self.prevstate

        return result

        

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
    
    
    def describe_location(self):
        result = []

        location = self.player.location

        result.append(simple_wrap_in_gamemessage(location.desk, bold=True))
        result.append(self.get_available_actions())

        return result
    

    def enter_combat(self, enemy):

        enemy.scale_enemy(self.world.danger_level)

        self.current_enemy = enemy

        self.state = GameState.COMBAT

        self.player.in_fight = True

        self.combat = CombatManager(
            self,
            self.player,
            enemy
        )

        return self.combat.start()
    

    def show_inventory(self):
        result = []

        if self.state != GameState.INVENTORY:
            self.prevstate = self.state 
            self.state = GameState.INVENTORY      

        result.extend(self.player.inventory.display(self.player))
        result.append(simple_wrap_in_gamemessage("Введите название предмета или 'Назад'"))

        return result