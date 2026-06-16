from random import choices, randint



class WorldState:
    def __init__(self):
        self.depth = 1
        self.danger_level = 1

        self.current_district = "forest"
        self.current_biome = "normal"

        self.biome_steps_counter = 0

        self.visited_locations = set()


    def try_change_district(self, location):
        if location.is_interior:
            return

        if self.depth % 5 == 0:
            possible_districts, weights = zip(*DISTRICT_TRANSITIONS[self.current_district])
            self.current_district = choices(possible_districts, weights)[0]


    def try_change_biome(self, location):
        if location.is_interior:
            return

        self.biome_steps_counter += 1

        if self.biome_steps_counter > 3:
            self.biome_steps_counter = 0

            if randint(0, 1):
                biome_keys = [key for key, w in BIOMES_CHANCES.items() if key != self.current_biome]
                biome_weights = [w for key, w in BIOMES_CHANCES.items() if key != self.current_biome]

                self.current_biome = choices(biome_keys, biome_weights)[0]





DISTRICT_TRANSITIONS = {
    "forest": [
        ("forest", 55),
        ("suburb", 45)
    ],

    "suburb": [
        ("suburb", 50),
        ("forest", 20),
        ("town", 30)
    ],

    "town": [
        ("town", 70),
        ("???", 10),
        ("industrial", 20)
    ],

    "industrial": [
        ("industrial", 70),
        ("town", 30)
    ]
}




# Сделать зависимости от depth
BIOMES_CHANCES = {
    "normal": 10,
    "overgrown": 3
}



