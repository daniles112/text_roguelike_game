from ..models import Biome
from loot import ITEMS_POOL
from ..registry import BIOMES


BIOMES.register()(
    Biome(
        key="normal",
        name="Обычная зона",
        danger_mod=1.0,
        enemy_pool={
            "dog": 6,
            "big_rat": 4
        },
        loot_pool=ITEMS_POOL["garbage"],
        object_pool=None,
        event_pool=None
    )
)


BIOMES.register()(
    Biome(
        key="overgrown",
        name="Заросшая зона",
        danger_mod=1.3,
        enemy_pool={
            "leaf_crawler": 10,
            "thorny_loach": 6,
            "leaf_gnawer": 3,
            "dog": 1
        },
        loot_pool=ITEMS_POOL["overgrown"],
        object_pool=None,
        event_pool=None
    )
)


