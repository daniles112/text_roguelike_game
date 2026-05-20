from game import Game
from player import Player
from data import LOCATION_TEMPLATES
from items import ITEMS
from UI import GameMessage, simple_wrap_in_gamemessage, color_text, print_colored, COLORS
from time import sleep
import pygame



def normalize_messages(messages):
    """Преобразует любой формат вывода в список GameMessage"""
    if isinstance(messages, GameMessage):
        return [messages]
    elif isinstance(messages, str):
        return [simple_wrap_in_gamemessage(messages)]
    elif isinstance(messages, list):
        normalized = []
        for item in messages:
            if isinstance(item, GameMessage):
                normalized.append(item)
            elif isinstance(item, str):
                normalized.append(simple_wrap_in_gamemessage(item))
            elif isinstance(item, list):
                for message in item:
                    if isinstance(message, GameMessage):
                        normalized.append(message)
                    elif isinstance(message, str):
                        normalized.append(simple_wrap_in_gamemessage(message))
            else:
                normalized.append(simple_wrap_in_gamemessage(str(item)))
        return normalized
    else:
        return [simple_wrap_in_gamemessage(str(messages))]


def display_messages(messages):
    """Выводит список GameMessage в консоль с форматированием"""
    for msg in messages:
        if msg.sound:
            pass

        text = []

        for part in msg.parts.parts:
            color = ""

            if part.color:
                color = COLORS[part.color]

            rendered = print_colored(part.text, color, bold=part.bold)
            text.append(rendered)

        print(" ".join(text))
        sleep(msg.delay)


pygame.init()

screen = pygame.display.set_mode((1000, 700))
clock = pygame.time.Clock()

font = pygame.font.Font(None, size=36)

running = True

button = pygame.Rect(
    50,
    600,
    150,
    50
)

log = ["тестовая локация",
        "Листогрыз нападает на вас",
        "Ваш ход"]

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if button.collidepoint(event.pos):
                log.append("Атака")


    screen.fill((25, 25, 25))
    
    y = 50

    for line in log:

        text = font.render(
            line,
            True,
            (255, 255, 255)
        )

        screen.blit(text, (50,y))

        y += 40

    button_text=font.render(
        "Атака",
        True,
        (255,255,255)
    )

    pygame.draw.rect(
    screen,
    (80,80,80),
    button
    )

    screen.blit(
        button_text,
        (85,615)
    )
    

    pygame.display.flip()

    clock.tick(60)
#_______________________________________

#_______________________________________

pygame.quit()



start_location = LOCATION_TEMPLATES["start"].create()

character = Player("Дил", location=start_location)

character.inventory.add_item(ITEMS["small_medkit"], 3)
character.inventory.add_item(ITEMS["fleshy_fruit"], 3)
character.inventory.add_item(ITEMS["dry_fiber"], 3)
character.equipment.equip(ITEMS["survivor_clothing"], character)
#character.equipment.equip(ITEMS["dull_knife"], character)
character.equipment.equip(ITEMS["test_weapon"], character)

game = Game(character)

# Выводим начальные сообщения
initial_messages = game.start()
display_messages(normalize_messages(initial_messages))

while True:
    user_input = input(">> ")
    messages = game.process_input(user_input)
    display_messages(normalize_messages(messages))

        

