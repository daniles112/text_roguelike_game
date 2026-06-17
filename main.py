from game import Game
from player import Player
from locations.generators import start_loc
from GUI import *
from items.registry import ITEMS
from time import sleep
import pygame
from states_handler import *
from settings import *
from typewriter import TypeWriter





#__________________INIT______________________


start_location = start_loc

character = Player("Дил", location=start_location)
inventory = character.inventory

inventory.add_item("small_medkit", 3)

start_weapon = ITEMS.get("test_weapon").create()
start_wear = ITEMS.get("survivor_clothing").create()

character.equipment.equip(start_weapon, character)
character.equipment.equip(start_wear, character)


game = Game(character)



#  - - - -



pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

game.typewriter = TypeWriter(game)

game.running = True

#__________________INIT_END____________________    



# Выводим начальные сообщения
initial_messages = game.start()

normalized_messages = normalize_messages(initial_messages)

for msg in normalized_messages:
    game.typewriter.add(msg)



#____________ОСНОВНОЙ ЦИКЛ_______________

while game.running:

    current_state = game.state
    current_handler = game.states_handler[current_state.value]
    current_screen = current_handler.screen

    for event in pygame.event.get():
        current_screen.handle_event(event)

    current_screen.draw(screen)

    current_screen.update(screen)

    game.typewriter.update()

    fps = clock.get_fps()
    pygame.display.set_caption(f"FPS: {fps:.1f}")
    fps_surface = FONT_SMALL.render(f"FPS: {fps:.1f}", False, TEXT)
    screen.blit(fps_surface, (10, 10))

    pygame.display.flip()

    clock.tick(60)

pygame.quit()




