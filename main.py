from game import Game
from player import Player
from data import LOCATION_TEMPLATES
from items import ITEMS
from GUI import *
from time import sleep
import pygame
from states_handler import *
from settings import *
from typewriter import TypeWriter









#__________________INIT______________________


start_location = LOCATION_TEMPLATES["start"].create()

character = Player("Дил", location=start_location)
inventory = character.inventory

inventory.add_item(ITEMS["small_medkit"], 3)
inventory.add_item(ITEMS["fleshy_fruit"], 3)
inventory.add_item(ITEMS["dry_fiber"], 3)
inventory.add_item(ITEMS["poisoned_knife"])
inventory.add_item(ITEMS["milk_can"])
inventory.add_item(ITEMS["dry_sorrel"])

character.equipment.equip(ITEMS["survivor_clothing"], character)
character.equipment.equip(ITEMS["sharp_knife"], character)
character.equipment.equip(ITEMS["test_weapon"], character)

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

    for event in pygame.event.get():
        game.current_state.handle_event(event)

    game.current_state.draw(screen)

    game.current_state.update(screen)

    game.typewriter.update()

    fps = clock.get_fps()
    pygame.display.set_caption(f"FPS: {fps:.1f}")
    fps_surface = FONT_SMALL.render(f"FPS: {fps:.1f}", False, TEXT)
    screen.blit(fps_surface, (10, 10))

    pygame.display.flip()

    clock.tick(60)

pygame.quit()




