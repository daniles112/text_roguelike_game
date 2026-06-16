from random import randint
from gamemessage import *
from colors import *
from loot import get_loot, LootTable


def take_damage_to_player(amount, player):
    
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



def search_with_damage(item_collection: LootTable, player, damage_amount=5, chance=100):
    
    result = []

    result.append(get_loot(item_collection, player, chance=chance))
    
    result.append(take_damage_to_player(damage_amount, player))
    
    return result