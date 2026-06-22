from abc import ABC, abstractmethod
#from UI import health_color, color_text
from random import randint, choice
from effects import EffectApply, PoisonEffect, CorrosionEffect, BleedEffect
from actions import *
from loot import Loot, LootTable, get_loot
from enemy_AI import *



class Entity(ABC):
    def __init__(self, name, type, max_hp, armor, base_damage, weapon=None, dodge_chance=0, miss_chance=0):
        self.name = name
        self.type = type
        self.max_hp = max_hp
        self.__hp = max_hp
        self.__armor = armor
        self.base_damage = base_damage
        self.weapon = weapon
        self.__dodge_chance = dodge_chance
        self.__miss_chance = miss_chance
        self.armor_modifiers = []
        self.effects = []

    @property
    def hp(self):
        return self.__hp
    
    @hp.setter
    def hp(self, value):
        self.__hp = max(0, min(value, self.max_hp))

    @property
    def armor(self):
        total = self.__armor

        for modifier in self.armor_modifiers:
            total += modifier.value

        return total
    
    @armor.setter
    def armor(self, value):
        self.__armor = max(-100, (min(value, 98)))

    @property
    def is_alive(self):
        return self.hp > 0
    
    @property
    def dodge_chance(self):
        return self.__dodge_chance
    
    @dodge_chance.setter
    def dodge_chance(self, value):
        self.__dodge_chance = max(0, min(value, 100))
    
    @property
    def miss_chance(self):
        return self.__miss_chance

    @miss_chance.setter
    def miss_chance(self, value):
        self.__miss_chance = max(0, min(value, 100)) 
    
    def __str__(self):
        return(f"Тип: {self.type}"
               f"\nИмя/Название: {self.name}"
               f"\nЗдоровье: {self.hp}/{self.max_hp}"
               f"\nБроня: {self.armor}"
               f"\nБазовый урон: {self.base_damage}")
    


    def get_damage(self):
        return self.base_damage
    

    def get_base_armor(self):
        return self.__armor
    

    def take_damage(self, damage):
        damage = self.modify_incoming_damage(damage)
        self.hp -= damage
        return damage
    


    def get_weapon(self):
        if self.weapon:
            return self.weapon
        else:
            return None


    def add_effect(self, effect, from_who):
        result = []
        
        result.append(effect.on_apply(from_who, self))

        effects_name = {eff.name: eff for eff in self.effects}

        if effect.name in effects_name and effect.stackable:
            for eff_key in effects_name:
                if effect.name == eff_key:
                    effects_name[eff_key].stack(effect.duration)
                    break
        else:
            self.effects.append(effect)

        return result


    def process_effect_start(self):
        if not self.effects:
            return ""
        
        result = []

        for effect in self.effects[:]:
            text = effect.on_turn_start(self)
            if text:
                result.append(text)

        return result


    def cleanup_effects(self):
        result = []

        remaining = []

        for effect in self.effects:

            result.append(effect.on_turn_end(self))

            if not effect.expired:
                remaining.append(effect)
            else:
                effect.on_remove(self)

        self.effects = remaining

        return result


    def modify_incoming_damage(self, damage):
        if self.effects:
            for effect in self.effects:
                damage = effect.modify_incoming_damage(damage)

            return damage
        return damage
    

    # Debug-методы
    def show_all(self):
        print(f"""Название: {self.name}
                  Здоровье: {self.print_hp()}
                  Броня: {self.armor}
                  Урон: {self.base_damage}
                  Шанс уклонения: {self.dodge_chance}
                  Шанс промаха: {self.miss_chance}
              """)
        print("СТАТУСЫ:")
        for eff in self.effects:
            print(f"{eff.name}: {eff.duration} ед.", sep="\n")


    


class Enemy(Entity):
    def __init__(self,
                name, 
                type, 
                desk, 
                max_hp, 
                armor, 
                base_damage, 
                behavior,
                loot_table,
                weapon,
                dodge_chance,
                miss_chance,
                status_elements: list):
        super().__init__(name, type, max_hp, armor, base_damage, weapon, dodge_chance, miss_chance)
        self.desk = desk
        self.loot_table = loot_table or []
        self.behavior = behavior
        self.status_elements = status_elements or []


    def take_turn(self, context):
        result = self.behavior.choose_action(self, context)
        return result
        

    def scale_enemy(self, danger_level):
        scale_mult = 1 + (danger_level / 100)
        self.base_damage = int(self.base_damage * scale_mult)
        self.max_hp = int(self.max_hp * scale_mult)
        self.hp = self.max_hp
        return self
    

    def apply_effects(self, target):

        result = []

        for status_el in self.status_elements:
            text = status_el.try_apply(target, self)

            if text:
                result.append(text)

        return result
    

    def on_dying(self, source):
        if self.loot_table:
            return get_loot(self.loot_table, source)





class EnemyTemplate:
    def __init__(self, 
                name, 
                type, 
                desk, 
                max_hp, 
                armor, 
                base_damage, 
                behavior,
                loot_table=None, 
                weapon=None, 
                dodge_chance=0, 
                miss_chance=0, 
                status_elements=None):
        
        self.name = name
        self.type = type
        self.desk = desk
        if isinstance(max_hp, tuple):
            self.max_hp = randint(max_hp[0], max_hp[1])
        else:
            self.max_hp = max_hp
        self.hp = max_hp
        self.armor = armor
        self.base_damage = base_damage
        self.behavior = behavior
        self.loot_table = loot_table
        self.weapon = weapon
        self.dodge_chance = dodge_chance
        self.miss_chance = miss_chance
        self.status_elements = status_elements


    def create(self):
        return Enemy(
            self.name,
            self.type,
            self.desk,
            self.max_hp,
            self.armor,
            self.base_damage,
            self.behavior,
            self.loot_table,
            self.weapon,
            self.dodge_chance,
            self.miss_chance,
            self.status_elements
            )


    


ENEMIES = {
    "wolf": EnemyTemplate(
        name="Волк",
        type="animal",
        desk="Из густых зарослей с низким рычанием выходит крупный серый волк. Его шерсть густая, " \
             "но в некоторых местах свалявшаяся и покрытая грязью. "
             "Жёлтые глаза внимательно следят за каждым вашим движением. ",
        max_hp=(30, 40),
        armor=5,
        base_damage=6,
        dodge_chance=15,
        miss_chance=10,
        loot_table=LootTable([
            Loot("sharp_fang", min_quantity=2, quantity=4, weight=25),
        ]),
        behavior=AggressiveBehavior()
    ),

    "bear": EnemyTemplate(
        name="Медведь",
        type="animal",
        desk="С громким треском веток из густых зарослей выходит крупный бурый медведь. " \
            "Он выглядит сильным и тяжёлым. Его шкура в некоторых местах свалялась, а морда выглядела свирепо - " \
            "он готов порвать любого на своем пути.",
        max_hp=(80, 110),
        armor=18,
        base_damage=14,
        dodge_chance=0,
        miss_chance=15,
        loot_table=LootTable([
            Loot("sharp_fang", min_quantity=2, quantity=4, weight=25),
        ]),
        behavior=StageBehavior([Swing, HeavyAttack])
    ), 

    "dog": EnemyTemplate(
        name="Бродячий пес", 
        type="animal", 
        desk="Из полумрака на вас смотрит тощий, " \
            "облезлый бродячий пёс. Его шкура висит клочьями, обнажая воспалённую кожу и старые раны. " \
            "Жёлтые, кривые зубы оскалены, а из пасти капает густая слюна. "
            "В мутных глазах ясно читается отчаянный, безумный голод. Когда-то это был обычный " \
            "дворовый пёс. Теперь же — озверевшее, голодное существо, готовое броситься на всё, " \
            "что шевелится.", 
        max_hp=(25, 40), 
        armor=0, 
        base_damage=5,
        loot_table=LootTable([Loot("sharp_fang", quantity=4)]),
        behavior=AggressiveBehavior()),

    "dog": EnemyTemplate(name="Бродячий пес", 
                         type="animal", 
                         desk="Из полумрака на вас смотрит тощий, " \
        "облезлый бродячий пёс. Его шкура висит клочьями, обнажая воспалённую кожу и старые раны. " \
        "Жёлтые, кривые зубы оскалены, а из пасти капает густая слюна. "
        "В мутных глазах ясно читается отчаянный, безумный голод. Когда-то это был обычный " \
        "дворовый пёс. Теперь же — озверевшее, голодное существо, готовое броситься на всё, " \
        "что шевелится.", 
        max_hp=(25, 40), 
        armor=0, 
        base_damage=5,
        loot_table=LootTable([Loot("sharp_fang", quantity=4)]),
        behavior=AggressiveBehavior()),

    "big_rat": EnemyTemplate(name="Крыса-мутант", type="animal", desk="Из тени с пронзительным писком на " 
        "вас бросается огромная серая крыса. Потрепанная, местами порванная шерсть встает дыбом. "
        "Красные, светящиеся глаза и густая слюна из пасти сигнализируют о том, что она голодна. "
        "От этой крысы исходит мерзотный, сырой запах, чем-то напоминающий гниль.",
        max_hp=(20, 35), 
        armor=0, 
        base_damage=4, 
        dodge_chance=15, 
        loot_table=LootTable([Loot("sharp_fang", quantity=4)]),
        behavior=AggressiveBehavior()),

    "concrete_lizzard": EnemyTemplate(name="Бетонная игуана", type="animal", desk="Из груды обломков " \
        "с тяжёлым скрежетом выбирается огромное существо. Гигантская рептилия, чьё тело " \
        "покрыто толстым, шершавым панцирем серо-бетонного цвета, который почти идеально сливается с руинами. "
        "Массивная голова с мощными челюстями медленно поворачивается в вашу сторону. " \
        "Короткие, но чрезвычайно сильные лапы с острыми когтями легко крошат мелкие камни под собой. По спине и бокам " \
        "тянутся ряды костяных наростов, напоминающие камни. ",
        max_hp=(30, 45), 
        armor=20, 
        base_damage=7,
        miss_chance=10, 
        behavior=DefensiveBehavior()),

    "duster": EnemyTemplate(name="Пылевик", type="humanoid", desk="Из плотного облака серой пыли к " \
        "вам приближается гуманоидное существо небольших размеров. Его силуэт едва угадывается в густой взвеси, "
        "постоянно осыпающейся с тела при каждом движении. "
        "Это худое, почти истощённое существо с серой, сухой, как пергамент, кожей. Конечности у него тонкие и "
        "вытянутые, больше похожие на сухие ветки, обтянутые пыльной кожей. Голова маленькая, слегка втянутая "
        "в плечи, а глаза — две узкие щели, забитые серой пылью. "
        "При движении с него непрерывно сыплется мелкая строительная крошка и штукатурка, создавая вокруг "
        "него постоянное серое облако, которое отлично скрывает его истинные очертания.",
        max_hp=(25, 35), 
        armor=0, 
        base_damage=5,
        miss_chance=10,
        dodge_chance=50, 
        behavior=StageBehavior([InAction, InAction, DustExplosion])),

    "leaf_crawler": EnemyTemplate(name="Моховик", type="plant", desk="Из густых зарослей с влажным шорохом " \
        "вырывается крупное сегментированное существо размером с большую собаку. "
        "Его длинное тело почти полностью покрыто ярко-зелёным мхом и мелкими листьями, что делает его практически "
        "невидимым среди растительности. По бокам туловища торчат острые хитиновые шипы, покрытые каким-то соком. "
        "Маленькая голова усеяна чёрными глазками, а мощные хелицеры, судя по всему, способны прокусить лист металла.",
        max_hp=(40, 55), 
        armor=10, 
        base_damage=7,
        miss_chance=15,
        dodge_chance=15, 
        status_elements=[(EffectApply(PoisonEffect, chance=40, duration=3))],
        loot_table=LootTable([Loot("sturdy_vine", quantity=1, weight=3), 
                              Loot("chitin_plate", quantity=1, weight=1)]),
        behavior=create_poisonous_defender()),

    "thorny_loach": EnemyTemplate(name="Шипастый вьюн", type="plant", desk="Внезапно одна из толстых лиан" \
        " приходит в движение. "
        "По всей длине ее тела торчат острые, покрытые соком, загнутые назад шипы." \
        "Голова представляет собой утолщение с несколькими рядами мелких, но очень острых зубов-подобий. "
        "Существо движется с пугающей скоростью и гибкостью, извиваясь и перекатываясь, словно гигантская " \
        "хищная верёвка. Оно легко обвивает препятствия и внезапно хлещет своим телом, пытаясь зацепить жертву " \
        "шипами и подтянуть к себе.",
        max_hp=(20, 30), 
        armor=0, 
        base_damage=12,
        miss_chance=10,
        dodge_chance=25, 
        status_elements=[(EffectApply(PoisonEffect, chance=40, duration=2))],
        loot_table=LootTable([Loot("sturdy_vine", quantity=2)]), 
        behavior=create_poisonous_attacker()), 
        
    "leaf_gnawer": EnemyTemplate(name="Листогрыз", type="insect", desk="С громким шуршанием и треском из " \
        "густых зарослей выпрыгивает насекомоподобное существо. Его размеры " \
        "можно сравнить со взрослым волком. Тело " \
        "почти полностью покрыто плотным слоем зелёных и бурых листьев, сросшихся с хитином. "
        "Передние конечности сильно развиты и заканчиваются широкими, зазубренными пластинами, " \
        "похожими на гигантские лезвия богомола. Голова частично скрыта под «шапкой» из листьев, " \
        "из-под которой видна пара фасеточных глаз. "
        "Гигантское насекомое издаёт характерный сухой, скрежещущий звук, размахивая своими передними конечностями. " \
        "Это существо способно в одиночку убить неподготовленного человека.",
        max_hp=(50, 65), 
        armor=15, 
        base_damage=9,
        dodge_chance=15,
        status_elements=[(EffectApply(PoisonEffect, chance=25, duration=3))], 
        loot_table=LootTable([Loot("chitin_plate", quantity=1, weight=1)]), 
        behavior=create_poisonous_attacker()),

    "rot_ball": EnemyTemplate(name="Гнилостный ком", type="rot", desk="С влажным чавканьем " \
        "и мерзким бульканьем из глубокой кучи гниющего мусора медленно поднимается органическая масса. " \
        "Это огромный, бесформенный ком из пищевых отходов, разложившейся органики, пластиковых пакетов и плесени. "
        "По поверхности постоянно лопаются пузыри, выпуская едкий зелёно-бурый газ. "
        "От существа исходит густой и тяжёлый смрад разложения, вызывающий рвотный рефлекс. " \
        "При передвижении ком оставляет за собой лужу из черно-зеленой жижи.",
        max_hp=(60, 80), 
        armor=10, 
        base_damage=7, 
        behavior=create_effects_spammer()),

    "iron_bug": EnemyTemplate(name="Железный жук", type="insect", desk="Из груды металлолома с громким " \
        "лязгом и скрежетом вываливается гигантский, размером с собаку, жук. Его тело покрыто " \
        "ржавыми пластинами и обломками железа, которые срослись с панцирем. Медленно поворачивая голову, " \
        "он обнажает свои острые и блестящие, как лезвия, жвала. Передвигаясь, его толстые лапы трутся друг о друга, " \
        "издавая характерный, противный металлический лязг.",
        max_hp=(60, 80), 
        armor=25, 
        base_damage=10, 
        behavior=create_defender()),

    "packager": EnemyTemplate(name="Пакетник", type="insect", 
        desk="С шуршанием, из груды мусора вылезает нечто, похожее на паукообразное. "
        "Старые пластиковые пакеты, мешки для мусора и обрывки плёнки образуют на теле структуру, " \
        "напоминающую раковину. Под этим слоем мусора проглядывается хитиновый панцирь."
        "Существо движется неуклюже, но быстро. Пакеты громко шуршат "
        "при каждом движении, а из разрывов панциря сочится чёрно-зелёная жижа. "
        "Когда он поворачивает голову, становятся видны острые хитиновые "
        "конечности и мелкие, блестящие глаза.",
        max_hp=(45, 60), 
        armor=20, 
        base_damage=7,
        dodge_chance=15,
        status_elements=[(EffectApply(CorrosionEffect, chance=50, duration=3))],   
        behavior=AggressiveBehavior()),

    "colosnik": EnemyTemplate(name="Колосник", type="plant", 
        desk="Высокий, почти в рост человека, плотный сноп сухой жёлтой травы внезапно приходит в " 
        "движение. Колосья, ставшие твёрдыми как проволока, начинают шевелиться и " \
        "поворачиваться в вашу сторону. Некоторые из них покрыты засохшей кровью предыдущих "
        "жертв. В центре этого куста находится мясистый, пульсирующий ствол, "
        "который медленно расширяется и сжимается, будто дышит.",
        max_hp=(60, 80), 
        armor=0, 
        base_damage=6,
        dodge_chance=25,
        miss_chance=15,
        status_elements=[(EffectApply(BleedEffect, chance=40, duration=3))],   
        loot_table=LootTable([Loot("dry_fiber", quantity=3, weight=20), 
                              Loot("colos_thorn", weight=10),
                              Loot("fleshy_fruit", weight=10),  
                              Loot("bloody_colos_thorn", weight=1)], rolls=2),
        behavior=create_bleed_hunter()),

    "stalk_rat": EnemyTemplate(name="Стеблегрыз", type="animal", 
        desk="В траве что-то яростно грызёт стебли. Внезапно на вас выпрыгивает мутировавшее существо — "
        "крыса, чьё тело почти полностью обвито проросшими сквозь него сухими стеблями. "
        "Местами шкура порвана, и из ран торчат острые колосья. Челюсти у нее непропорционально "
        "большие и постоянно двигаются, будто она не может перестать грызть.",
        max_hp=(35, 45), 
        armor=5, 
        base_damage=7,
        dodge_chance=32,
        miss_chance=10,
        loot_table=LootTable([Loot("dry_sorrel", quantity=1)]),  
        behavior=HunterBehavior()),                
}