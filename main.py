from game import Game

from GUI import *
from player import create_player
from locations.generators import start_loc
import pygame
from screens import *
from settings import *
from typewriter import TypeWriter
from screen_manager import ScreenManager, MainMenuScreen


# ________________________INIT____________________________

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

game = Game(create_player("Кейл", location=start_loc))

game.typewriter = TypeWriter(game)

game.running = True

# РЕГИСТРИУЕМ ЭКРАНЫ
manager = game.screen_manager

manager.register("main_menu", MainMenuScreen(game))
manager.register("explore", ExploreScreen(game))
manager.register("inventory", InventoryScreen(game))
manager.register("equipment", EquipmentScreen(game))
manager.register("precombat", PreCombatScreen(game))
manager.register("combat", CombatScreen(game))
manager.register("event", EventScreen(game))
manager.register("preview", PreviewScreen(game))

manager.set_screen("main_menu")

#__________________INIT_END____________________    





# ====================== MAIN MENU ======================

while game.running:

    for event in pygame.event.get():
        manager.handle_event(event)

    manager.draw(screen)
    manager.update(screen)

    game.typewriter.update()
    
    # FPS METER
    fps = clock.get_fps()
    pygame.display.set_caption(f"FPS: {fps:.1f}")
    fps_surface = FONT_SMALL.render(f"FPS: {fps:.1f}", False, TEXT)
    screen.blit(fps_surface, (10, 10))

    pygame.display.flip()

    clock.tick(60)


pygame.quit()




