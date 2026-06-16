from loot import LootTable, Loot
from items import ITEMS



ITEM_COLLECTIONS = {
    "berry_bush": LootTable([
                Loot("black_berry", min_quantity=3, quantity=8), 
                Loot("red_berry", min_quantity=3, quantity=8),
                Loot("purple_berry", min_quantity=3, quantity=8),
                Loot("yellow_berry", min_quantity=3, quantity=8),
                 ]
                 ),
    "strange_mushroom":  LootTable([
                Loot("strange_redcap", min_quantity=2, quantity=5, weight=45), 
                Loot("strange_redcap_toxic", min_quantity=2, quantity=5, weight=40),
                Loot("strange_redcap_psyche", min_quantity=2, quantity=3, weight=7),
                 ]
                 ),
    "bush_loot": LootTable([
                Loot("ragged_cloth", min_quantity=1, quantity=2, weight=45), 
                Loot("sturdy_vine", min_quantity=1, quantity=2, weight=35),
                Loot("rusty_crowbar", min_quantity=1, quantity=1, weight=5),
                Loot("cloth_bandage", min_quantity=1, quantity=1, weight=10),
                 ]
                 ),
    "fallen_tree_loot":  LootTable([
                Loot("tinder_polypore", min_quantity=1, quantity=2, weight=40), 
                Loot("forest_moss", min_quantity=3, quantity=5, weight=60),
                 ],
                 rolls=3
                 ),
    "jewelry": LootTable([
                Loot("silver_ring", min_quantity=1, quantity=2, weight=35), 
                Loot("gold_earring", min_quantity=1, quantity=2, weight=15),
                Loot("ruby_pendant", min_quantity=1, quantity=1, weight=5),
                Loot("golden_cross", min_quantity=1, quantity=1, weight=15),
                Loot("ancient_coin", min_quantity=1, quantity=1, weight=35),
                Loot("emerald_ring", min_quantity=1, quantity=1, weight=5),
                 ]  
                 ),
}

ITEM_COLLECTIONS["hidden_cache_loot"] = LootTable([
    Loot("silver_ring", min_quantity=1, quantity=1, weight=15),
    Loot("ruby_pendant", min_quantity=1, quantity=1, weight=5),
    Loot("golden_cross", min_quantity=1, quantity=1, weight=10),

    # Полезные предметы
    Loot("small_medkit", min_quantity=1, quantity=1, weight=25),
    Loot("gas_lighter", min_quantity=1, quantity=1, weight=15),
    Loot("honey_jar", min_quantity=1, quantity=1, weight=10),
    Loot("rusty_crowbar", min_quantity=1, quantity=1, weight=14),
    Loot("rusted_machete", min_quantity=1, quantity=1, weight=8),

    # Материалы
    Loot("gas_can", min_quantity=1, quantity=1, weight=8),
], rolls=3)