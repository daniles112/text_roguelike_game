from random import randint
from gamemessage import *
from colors import *


def take_damage_to_player(amount, context):
    player = context["player"]

    damage = randint(int(amount * 0.7), int(amount * 1.3))

    player.hp -= damage

    text = (
        RichText()
    .add(player.name)
    .add("получил")
    .add(damage, color=RED)
    .add("урона!", color=RED)
    )

    return GameMessage(text, char_delay=SLOW_TEXT)



def start_combat_with_enemy(enemy_template, context):
    game = context["game"]

    game.enter_combat(enemy_template.create())



# ИСПОЛЬЗУЕТСЯ В КОНСОЛЬКОЙ ВЕРСИИ
"""
def wrap_text_in_frame(text: str,
                      left_upper="╔",
                      side_hor="═",
                      side_ver="║",
                      right_upper="╗",
                      left_lower="╚",
                      right_lower="╝",
                      lenght=15,
                      color=None):
        
        result = []
        result.append(left_upper + side_hor * (lenght + 2) + right_upper)
        result.append(f"{side_ver} " + text.center(lenght) + f" {side_ver}")
        result.append(left_lower + side_hor * (lenght + 2) + right_lower)

        result = "\n".join(result)

        if color:
              return color_text(result, color=COLORS.get(color, color))

        return result
"""

