from abc import ABC
from GUI import *
import pygame
from settings import HEIGHT, WIDTH
from random import random, randint
from math import sin


#_______________ГРАФИКА___________________

# ВЕРТИКАЛЬНЫЕ ПОЛОСЫ (OLD TERMINAL EFFECT)
scanlines = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
for y in range(0, HEIGHT, 4):
    pygame.draw.line(scanlines, (0,0,0, 150), (0,y), (WIDTH,y))

noise_surface = pygame.Surface((WIDTH, 4), pygame.SRCALPHA)
overlay_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)



class Screen(ABC):

    def __init__(self, game):
        self.game = game
        self.buttons = []


    def handle_event(self, event):

        if event.type == pygame.QUIT:
            self.game.running = False

        # НЕВОЗМОЖНОСТЬ СДЕЛАТЬ ДЕЙСТВИЕ ПРИ НЕЗАВЕРШЕННОЙ ПЕЧАТИ ТЕКСТА + СКИП ЕСЛИ БЫЛО НАЖАТИЕ КЛАВИШИ
        elif not self.game.typewriter.finished:
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                self.game.typewriter.part_skip()

            return
        
        # ОБРАБОТКА НАЖАТЫХ ХОТКЕЕВ
        self.handle_hotkeys(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            for button in self.buttons:
                if button.clicked(event.pos):

                    if button.turn_off:
                        return

                    self.game.typewriter.skip_all()
                    messages = self.game.process_input(button.command)

                    self.add_log(messages)


    def update(self, screen):
        time = pygame.time.get_ticks()/1000

        # РИСУЕМ OLD TERMINAL EFFECT
        screen.blit(scanlines, (0, 0))

        # NOISE EFFECT
        if random() > 0.5:
            for i in range(5):

                y = randint(0, HEIGHT)

                alpha = randint(5,20)

                noise_surface.fill((120,255,120,alpha))

                screen.blit(noise_surface,(0,y))

        # СДВИГ ЭКРАНА
        offset_x = 0
        if random() < 0.02:
            offset_x = randint(-2,2)
            frame = screen.copy()
            screen.blit(frame, (offset_x,0))

        # ОВЕРЛЕЙ
        brightness = 30 + sin(time*2)*5
        overlay_surface.fill((20, 40, 20, brightness))
        screen.blit(overlay_surface, (0,0))
                                                    

    def draw(self, screen):
        pass


    def handle_hotkeys(self, event):

        if event.type != pygame.KEYUP:
            return

        for button in self.buttons:

            if button.hotkey == event.key:

                if button.turn_off:
                    return

                self.game.typewriter.skip_all()

                messages = self.game.process_input(button.command)

                self.add_log(messages)

                break


    def add_log(self, messages):

        normalized_messages = normalize_messages(messages)

        #append_messages_to_log(normalized_messages, self.game.log)

        for msg in normalized_messages:
            self.game.typewriter.add(msg)

        self.game.scroll_offset = scroll_to_bottom(self.game.log)

    
    def get_buttons(self):
        pass


    def on_enter(self):
        self.game.scroll_offset = scroll_to_bottom(self.game.log)





class ExploreScreen(Screen):

    def __init__(self, game):
        super().__init__(game)
        self.location_buttons = []
        self.object_buttons = []
        self.player = game.player

        from GUI import LOCATIONS_RECT
        self.loc_x = LOCATIONS_RECT.x
        self.loc_y = LOCATIONS_RECT.y

        from GUI import OBJECTS_RECT
        self.obj_x = OBJECTS_RECT.x
        self.obj_y = OBJECTS_RECT.y




    def handle_event(self, event):
        super().handle_event(event)

        log = self.game.log
        
        if event.type == pygame.MOUSEWHEEL:

            self.game.scroll_offset -= event.y
            self.game.scroll_offset = clamp_scroll_offset(log, self.game.scroll_offset)

    
    def update(self, screen):
        self.buttons = self.get_buttons()
        self.location_buttons = self.get_locations_buttons()
        self.object_buttons = self.get_object_buttons()
        self.buttons.extend(self.location_buttons)
        self.buttons.extend(self.object_buttons)

        super().update(screen)


    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()
        
        draw_window(screen)

        draw_info_panel(screen, self.player, font, small_font, 725, 50)

        draw_buttons(self.buttons, screen, font, pressed_keys)

        draw_next_locations(screen, self.location_buttons)

        if self.object_buttons:
            draw_objects(screen)

        #draw_location_debug_info(screen, self.player.location, font, small_font, 25, 560)

        draw_messages(screen, self.game, font, self.game.scroll_offset)


    def get_buttons(self):

        buttons = []

        buttons.append(Button("Осмотреться", "осмотреться", 50, 500, hotkey=pygame.K_SPACE))

        if self.player.location.search_data["searchable"]:

            search_button = Button("Обыскать", "обыскать", 50, 540, hotkey=pygame.K_s)
            search_button.turn_off = self.player.location.search_data["is_searched"]

            buttons.append(search_button),
    
        else:
            buttons.append(Button("____", "____", 50, 540)),
        
        buttons.extend([Button("Инвентарь", "инвентарь", 50, 580, hotkey=pygame.K_i),
                        Button("Экипировка", "экипировка", 50, 620, hotkey=pygame.K_u)])

        return buttons
    

    def get_locations_buttons(self):
        buttons = []

        add = 0
        for i, name in enumerate(self.player.location.exits):
            buttons.append(Button(text=name, 
                                  command=name, 
                                  x=self.loc_x+155, 
                                  y=self.loc_y+add, 
                                  width=170, 
                                  height=30, 
                                  hotkey=pygame.K_1 + i,
                                  center=False,
                                  ))
            add += 45
    
        return buttons


    def get_object_buttons(self):
        interactable_objects = [loc_obj for loc_obj in self.player.location.objects if loc_obj.isinteractable]

        if not interactable_objects:
            return []

        buttons = []

        add = 15
        for i, obj in enumerate(interactable_objects):
            buttons.append(Button(text=obj.title, 
                                  command=obj.uid, 
                                  x=self.obj_x+35, 
                                  y=self.obj_y+add, 
                                  width=170, 
                                  height=30, 
                                  hotkey=getattr(pygame, ["K_z", "K_x", "K_c"][i]),
                                  center=False,
                                  turn_off=not obj.can_interact))
            add += 45

        return buttons
    




class CombatScreen(Screen):

    def __init__(self, game):
        super().__init__(game)
        self.player = game.player


    def handle_event(self, event):
        super().handle_event(event)
        
        log = self.game.log

        if event.type == pygame.MOUSEWHEEL: 
            self.game.scroll_offset -= event.y
            self.game.scroll_offset = clamp_scroll_offset(log, self.game.scroll_offset)


    def update(self, screen):
        self.buttons = self.get_buttons()

        super().update(screen)


    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_window(screen)

        draw_info_panel(screen, self.player, font, small_font, 725, 50)

        draw_info_panel(screen, self.game.current_enemy, font, small_font, 725, 375, enemy=True)

        draw_buttons(self.buttons, screen, font, pressed_keys)

        draw_messages(screen, self.game, font, self.game.scroll_offset)

    
    def get_buttons(self):
        
        return [
            Button("Атака", "атака", 50, 500, hotkey=pygame.K_a),
            Button("Инвентарь", "инвентарь", 50, 540, hotkey=pygame.K_i),
            Button("Защита", "защита", 50, 580, hotkey=pygame.K_d),
            Button("Сбежать", "бежать", 50, 620, hotkey=pygame.K_q)
        ]





class PreCombatScreen(Screen):

    def __init__(self, game):
        super().__init__(game)
        self.player = game.player


    def handle_event(self, event):
        super().handle_event(event)
        
        log = self.game.log

        if event.type == pygame.MOUSEWHEEL: 
            self.game.scroll_offset -= event.y
            self.game.scroll_offset = clamp_scroll_offset(log, self.game.scroll_offset)


    def update(self, screen):
        self.buttons = self.get_buttons()

        super().update(screen)


    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_window(screen)

        draw_info_panel(screen, self.player, font, small_font, 725, 50)

        draw_buttons(self.buttons, screen, font, pressed_keys)

        draw_messages(screen, self.game, font, self.game.scroll_offset)

    
    def get_buttons(self):
        
        return [
            Button("Ждать", "ждать", 50, 500, hotkey=pygame.K_w),
            Button("Бежать", "бежать", 50, 540, hotkey=pygame.K_q)
        ]
        
        




class InventoryScreen(Screen):
    
    def __init__(self, game):
        super().__init__(game)
        self.inventory = game.player.inventory
        self.selected_index = 0
        self.description_scroller = ScrollableArea(ITEM_DESCRIPTION_RECT)

    
    def handle_event(self, event):

        if event.type == pygame.QUIT:
            self.game.running = False

        elif not self.game.typewriter.finished:
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                self.game.typewriter.part_skip()

        elif event.type == pygame.MOUSEWHEEL:
            if self.description_scroller.rect.collidepoint(pygame.mouse.get_pos()):
                self.description_scroller.update_scroll(-event.y)
        
        self.handle_hotkeys(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            for button in self.buttons:

                if button.clicked(event.pos):

                    if button.command == "использовать":
                        self.use_current_item()
                        break

                    elif button.command == "выбросить":
                        self.remove_current_item()
                        break

                    messages = self.game.process_input(button.command)

                    self.add_log(messages)

        elif event.type == pygame.KEYDOWN:

            if event.key in [pygame.K_DOWN, pygame.K_s]:
                self.selected_index += 1

                if self.selected_index >= len(self.inventory.slots):
                    self.selected_index = 0   # переход в начало

            elif event.key in [pygame.K_UP, pygame.K_w]:
                self.selected_index -= 1

                if self.selected_index < 0:
                    self.selected_index = len(self.inventory.slots) - 1

            elif event.key == pygame.K_RETURN:
                self.use_current_item()


    def update(self, screen):
        self.buttons = self.get_buttons()
        
        super().update(screen)

        
    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_inventory(screen, self.inventory, font, small_font, self.selected_index, self.description_scroller)

        draw_buttons(self.buttons, screen, font, pressed_keys)


    def handle_hotkeys(self, event):

        if event.type != pygame.KEYUP:
            return

        for button in self.buttons:

            if event.key == pygame.K_e:
                self.use_current_item()
                break

            elif event.key == pygame.K_q:
                self.remove_current_item()
                break

            elif event.key == button.hotkey:
                
                messages = self.game.process_input(button.command)

                self.add_log(messages)

                break

    
    def on_enter(self):
        super().on_enter()
        self.sync_selected_item()


    def sync_selected_item(self):
        selected_slot = self.inventory.slots[self.selected_index]
        self.game.selected_item = selected_slot.item

    
    def use_current_item(self):
        current_item = self.inventory.slots[self.selected_index].item
        if not current_item:
            return ""

        messages = self.game.use_item(current_item)
        self.add_log(messages)

    
    def remove_current_item(self):
        current_item = self.inventory.slots[self.selected_index].item

        if not current_item:
            return ""
        
        messages = self.game.remove_item(current_item)
        self.add_log(messages)
        

    
    def get_buttons(self):
        
        return [
            Button("Использовать", "использовать", 80, 540, hotkey=pygame.K_e),
            Button("Выбросить", "выбросить", 80, 580, hotkey=pygame.K_q),
            Button("Назад", "назад", 80, 620, hotkey=pygame.K_ESCAPE)
        ]
    





class EquipmentScreen(Screen):
    
    def __init__(self, game):
        super().__init__(game)
        self.player = game.player
        self.selected_index = 0
        self.description_scroller = ScrollableArea(ITEM_DESCRIPTION_RECT)

    
    def handle_event(self, event):

        if event.type == pygame.QUIT:
            self.game.running = False

        elif not self.game.typewriter.finished:
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                self.game.typewriter.part_skip()
            return

        self.handle_hotkeys(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            for button in self.buttons:

                if button.clicked(event.pos):

                    if button.command == "снять":
                        messages = self.game.unequip_current_item(self.selected_index)
                        self.add_log(messages)
                        break

                    messages = self.game.process_input(button.command)

                    self.add_log(messages)

        elif event.type == pygame.KEYDOWN:

            if event.key in [pygame.K_DOWN, pygame.K_s]:
                self.selected_index += 1

                if self.selected_index > 2:
                    self.selected_index = 0 

            elif event.key in [pygame.K_UP, pygame.K_w]:
                self.selected_index -= 1

                if self.selected_index < 0:
                    self.selected_index = 2

            elif event.key == pygame.K_RETURN:
                messages = self.game.unequip_current_item(self.selected_index)
                self.add_log(messages)


    def update(self, screen):
        self.buttons = self.get_buttons()
        
        super().update(screen)

        
    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_equipment(screen, self.player, font, small_font, self.selected_index, self.description_scroller)

        draw_buttons(self.buttons, screen, font, pressed_keys)


    def handle_hotkeys(self, event):

        if event.type != pygame.KEYUP:
            return

        for button in self.buttons:

            if event.key == pygame.K_q:
                messages = self.game.unequip_current_item(self.selected_index)
                self.add_log(messages)
                break

            elif event.key == button.hotkey:
                
                messages = self.game.process_input(button.command)

                self.add_log(messages)

                break


    def get_buttons(self):
        
        return [
            Button("Снять", "снять", 80, 540, hotkey=pygame.K_q),
            Button("Назад", "назад", 80, 580, hotkey=pygame.K_ESCAPE)
        ]
    




class EventScreen(Screen):

    def __init__(self, game):
        super().__init__(game)
        self.player = game.player


    def handle_event(self, event):
        super().handle_event(event)
        
        log = self.game.log

        if event.type == pygame.MOUSEWHEEL: 
            self.game.scroll_offset -= event.y
            self.game.scroll_offset = clamp_scroll_offset(log, self.game.scroll_offset)


    def update(self, screen):
        self.buttons = self.get_buttons()

        super().update(screen)


    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_window(screen)

        draw_info_panel(screen, self.player, font, small_font, 725, 50)

        draw_buttons(self.buttons, screen, font, pressed_keys)

        draw_messages(screen, self.game, font, self.game.scroll_offset)

    
    def get_buttons(self):
        
        buttons = []

        for i, choice_text in enumerate(self.game.current_event.choices):
            buttons.append(Button(choice_text, choice_text, 50, 500 + len(buttons) * 40, hotkey=pygame.K_1 + i))

        return buttons
        


    
class PreviewScreen(Screen):

    def __init__(self, game):
        super().__init__(game)
        self.player = game.player

    
    def handle_event(self, event):
        super().handle_event(event)
        
        log = self.game.log

        if event.type == pygame.MOUSEWHEEL: 
            self.game.scroll_offset -= event.y
            self.game.scroll_offset = clamp_scroll_offset(log, self.game.scroll_offset)


    def update(self, screen):
        self.buttons = self.get_buttons()

        super().update(screen)


    def draw(self, screen):

        pressed_keys = pygame.key.get_pressed()

        draw_window(screen)

        draw_info_panel(screen, self.player, font, small_font, 725, 50)

        draw_buttons(self.buttons, screen, font, pressed_keys)

        draw_messages(screen, self.game, font, self.game.scroll_offset)


    def get_buttons(self):
        
        buttons = []

        if not self.game.current_object:
            return []

        for i, action_key in enumerate(self.game.current_object.action_handler.keys()):
            buttons.append(Button(action_key.capitalize(), action_key, 50, 500 + len(buttons) * 40, hotkey=pygame.K_1 + i))

        buttons.append(Button("Назад", "назад", 50, 500 + len(buttons) * 40, hotkey=pygame.K_ESCAPE))

        return buttons