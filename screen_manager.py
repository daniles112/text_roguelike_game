from GUI import draw_screen_effects, Button, draw_buttons, FONT_BIG, draw_window
import pygame




class ScreenManager:

    def __init__(self):
        self.screens = {}
        self.current_screen = None


    def register(self, name, screen):
        self.screens[name] = screen


    def set_screen(self, name):
        if name in self.screens:
            self.current_screen = self.screens[name]
            if hasattr(self.current_screen, 'on_enter'):
                self.current_screen.on_enter()


    def handle_event(self, event):
        if self.current_screen:
            self.current_screen.handle_event(event)

    def update(self, screen):
        if self.current_screen:
            self.current_screen.update(screen)

    def draw(self, screen):
        if self.current_screen:
            self.current_screen.draw(screen)
    





class MainMenuScreen:

    def __init__(self, game):
        self.buttons = []
        self.game = game


    def handle(self, command):    

        if command == "новая игра":
            self.game.start_new_game()
            self.game.game_started = True
            self.game.screen_manager.set_screen("explore")

        elif command == "продолжить":
            if self.game.load_game():
                print("Игра загружена")
            else:
                print("Не удалось загрузить сохранение")

        elif command == "настройки":
            pass

        elif command == "выйти":
            self.game.running = False


    def handle_event(self, event):

        if event.type == pygame.QUIT:
            self.game.running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            for button in self.buttons:
                if button.clicked(event.pos):

                    if button.turn_off:
                        return

                    self.handle(button.command)


    def update(self, screen):

        draw_screen_effects(screen)

        self.buttons = self.get_buttons(screen)



    def draw(self, screen):

        draw_buttons(self.buttons, screen, FONT_BIG)



    def get_buttons(self, screen):
        x = 50
        start_y = 340
        spacing = 70

        buttons = []

        if self.game.save_manager.has_save():
            buttons.append(Button("ПРОДОЛЖИТЬ", "продолжить", x, start_y, center=False))
            start_y = start_y + spacing
        
        buttons.extend([Button("НОВАЯ ИГРА", "новая игра", x, start_y, center=False),
                        Button("НАСТРОЙКИ", "настройки", x, start_y + spacing, center=False),
                        Button("ВЫЙТИ", "выйти", x, start_y + spacing*2, center=False)])

        return buttons


