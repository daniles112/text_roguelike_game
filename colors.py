from enum import Enum





# РЕДКОСТИ
class Rarity(Enum):
    GARBAGE = "garbage"
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"


RARITY_COLORS = {
    Rarity.GARBAGE: (100, 130, 100), # серый
    Rarity.COMMON: (200, 240, 200), # белый,
    Rarity.UNCOMMON: (90, 220, 90),  # зеленый
    Rarity.RARE: (70, 130, 220),  # синий
    Rarity.EPIC: (210, 120, 255),  # фиолетовый
    Rarity.LEGENDARY: (255, 80, 120),   # красно-розовый
}


# ТЕРМИНАЛ
GREEN = (90, 220, 90)
DIM_GREEN = (70, 170, 70)
TERMINAL_GREEN = (120, 255, 120)
DARK_GREEN = (25, 50, 25)
RED = (200, 70, 70)
YELLOW = (200, 220, 70)
ORANGE = (220, 140, 60)

# ОБЩЕЕ
DESCRIPTION = (180,220,180)
DIALOG      = (120,220,255)

DAMAGE      = (255,120,120)


POISON      = (90,140,10)
BLEED       = (140, 20, 20)
CORROSION   = (170, 140, 30)
BLIND       = (255, 255, 240)
REGEN       = (40, 230, 80)

LOOT        = (255,220,120)
MONEY       = (255,255,120)

SYSTEM      = (170,200,170)

SOUND       = (150,150,150)

LOCATION    = (120,255,200)

WARNING     = (255,180,80)

CRITICAL    = (255,80,80)

MISS        = (150, 200, 150)

SOUND       = (120, 120, 120)

SYSTEM      = (180, 180, 180)

ENEMY_NAME  = (200, 180, 100)
PLAYER_NAME = (100, 180, 200)





def calculate_item_color(item):

    rarity = item.rarity

    rarity_enum = Rarity(rarity)
    rarity_color = RARITY_COLORS.get(rarity_enum, (255, 200, 0))

    return rarity_color

