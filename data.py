from actions import Move, Search
from events import FightEventFactory, LootEventFactory, NothingEventFactory, RiskyEventFactory
from random import choice


# В ДАННЫЙ МОМЕНТ НЕ ИСПОЛЬЗУЕТСЯ. ЛОГИКА ПОЛНОСТЬЮ ПЕРЕПИСАНА В ФАЙЛЕ location.py

class WorldGenerator:
    def __init__(self, templates):
        self.templates = templates
        self.depth = 0
        self.last_location = []


    def create_from_key(self, key):
        return self.templates[key].create()
    
    
    def create_from_tags(self, tags):
        candidates = []

        for t in self.templates.values():
            if t.tags == tags:
                candidates.append(t)

        if not candidates:
            for t in self.templates.values():
                if t.tags & tags:
                    candidates.append(t)

        # candidates = self.filter_location(candidates)
        # отбор из локаций, которые не встречались последние 3 раза.

        if not candidates:
            return "НОВЫХ ЛОКАЦИЙ НЕ НАЙДЕНО"

        return choice(candidates).create()
    

    def filter_location(self, locations):
        locations = list(filter(lambda t: t.key not in self.last_location[-3:], locations)) 
        return locations



    def generate_next(self, value):
        self.depth += 1
        if isinstance(value, str):
            return self.create_from_key(value)
        
        elif isinstance(value, list):
            return self.create_from_tags(set(value))



class WorldState:
    def __init__(self):
        self.danger_level = 1



class Location:
    def __init__(self, key, tags, enter_message, desk, loot_pool, events_pool, enemy_pool, actions, next_locations):
        self.key = key
        self.tags = set(tags)
        self.enter_message = enter_message
        self.desk = desk
        self.search_data = {
            "loot_pool": loot_pool,
            "searched": False
        }
        self.events_pool = events_pool
        self.enemy_pool = enemy_pool
        self.actions = actions
        self.next_locations = next_locations


    def resolve_exit(self, key, generator):
        v = self.next_locations.get(key)

        if isinstance(v, Location):
            return v

        new_loc = generator.generate_next(v)
        self.next_locations[key] = new_loc

        return new_loc

   


class LocationTemplate:
    def __init__(self, tags, key, enter_message, desk, loot_pool, events_pool, enemy_pool, actions, next_locations):
        self.key = key
        self.tags = set(tags)
        self.enter_message = enter_message
        self.desk = desk
        self.loot_pool = loot_pool
        self.events_pool = events_pool
        self.enemy_pool = enemy_pool
        self.actions = actions
        self.next_locations = dict(next_locations)

    def create(self):
        return Location(
            self.key,
            self.tags,
            self.enter_message,
            self.desk,
            self.loot_pool,
            self.events_pool,
            self.enemy_pool,
            self.actions,
            dict(self.next_locations)
        )
    





LOCATION_TEMPLATES = {
    # СТАРТОВАЯ ЛОКАЦИИ / НАЧАЛО
    "start": LocationTemplate(
        key="start",
        tags=set(["start"]),
        enter_message=("Перед вами картина: серый, разрушенный город, повидавший многое. "
                       "Городские руины шепчут вам, что это место крайне негостепреимно."),
        desk=("Серый городской пейзаж, руины, обвалившиеся жилые монолиты..."
              "\nВам кажется, что добра здесь ждать не стоит. Правда, других вариантов у вас нет. "
              "Ваша цель - продлить и без того короткую жизнь, ведь умирать вам, пока что, не хочется. "
              "\nГустые черные тучи нагоняют и без того тоскливой серости в умерший город."),
        loot_pool="",
        events_pool=[],
        enemy_pool=[("dog", 10), ("big_rat", 5)],
        actions={"переместиться": Move()}, next_locations={"на дорогу": "road#1", "к зданиям": ["buildings"], "тест": "test_loc"})
        ,
        # ТЕСТИРОВАНИЕ И ОТЛАДКА
    "test_loc": LocationTemplate(
        key="test_loc",
        tags=set(["None"]),
        enter_message=("Тестовая локация"),
        desk=("Тестовая локация"),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 1), 
                     (RiskyEventFactory("crack_in_building"), 999)],
        enemy_pool=[("leaf_crawler", 1), ("thorny_loach", 1), ("leaf_gnawer", 1), ("iron_bug", 1), ("rot_ball", 1),
                    ("packager", 1), ("duster", 1), ("colosnik", 999)],
        actions={"переместиться": Move()}, next_locations={"на дорогу": "road#1", "к зданиям": ["buildings"]})
        ,

        # ЗДАНИЯ / ИНФРАСТРУКТУРА

        # МАГАЗИН #1
    "shop #1": LocationTemplate(
        key="shop#1",
        tags=set(["shop", "buildings"]),
        enter_message=("Вы подошли к заброшенному магазину. На удивление, он выглядит вполне целым. "
        "Не считая разбитых окон. Идея о том, что его еще обслуживают, показалась вам смешной."),
        desk=("Осмотрев это здание целиком, становится ясно, что это простой, средних размеров продуктовый "
        "магазинчик. У входа виднелась ржавая, пошкребанная и помятая вывеска - 'СЕМЕРКА'. О сети этих магазинов "
        "вы понаслышаны издавна. Вас пробирает ностальгия.\nНаверняка внутри что-то есть! (надежда умирает последней)."),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 2), 
                     (LootEventFactory("У входа вы замечаете, как что-то валяется."), 4),
                     (NothingEventFactory("Знакомый магазин. - произносите вы."), 4)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Вы тщательно обыскиваете вход в магазин.")},
        next_locations={"зайти внутрь": "shop #1 inside", "пройти мимо": ["buildings"]})
        ,
    "shop #1 inside": LocationTemplate(
        key="shop#1_inside",
        tags=set(["inside"]),
        enter_message=("Вы зашли внутрь магазина. На глаза сразу попадается касса."),
        desk=("Внутри этот магазин оказался на вид хуже, чем снаружи. Всяческий разбросанный мусор: пакеты, "
        "пластик, гнилые жестянки и мокрая бумага создавали неуютную атмосферу. Пахло здесь отвратительно - смесь "
        "отходов, металла и дешевого пластика. Не работал свет (что неудивительно) и протекала крыша. "
        "Остается надеяться, что здесь осталось хоть что-то полезное..."),
        loot_pool="low_tier_foodshop",
        events_pool=[(LootEventFactory("Под вашими ногами что-то есть..."), 4),
                     (NothingEventFactory("Да уж... - недовольным голосом бормочите вы"), 5)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Вы отбрасываете взгляд на поиск чего-то полезного...")},
        next_locations={"к кассе": "shop #1 inside#1", "к прилавкам": "shop #1 inside#2"})
        ,    
    "shop #1 inside#2": LocationTemplate(
        key="shop#1_inside#2",
        tags=set(["inside"]),
        enter_message=("Вы подходите к прилавкам."),
        desk=("Вы проходите прилавок за прилавком и броским взглядом ищите что-нибудь интересное. "
        "Большая часть прилавков пустует, остальная часть вообще отсутствует или свисает вниз. "
        "Когда-то наполненный провиантом продуктовый магазин превратился в пустующую и пыльную коробку."),
        loot_pool="low_tier_foodshop",
        events_pool=[(LootEventFactory("На прилавке что-то есть..."), 6),
                     (NothingEventFactory("Пусто. - замечаете вы."), 4)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Отчаявшись, вы с новыми силами проходите по всем прилавкам.")},
        next_locations={"к кассе": "shop #1 inside#1", "выйти": ["exit", "town"]})
        ,    
    "shop #1 inside#1": LocationTemplate(
        key="shop#1_inside#1",
        tags=set(["inside"]),
        enter_message=("Вы подходите к кассе."),
        desk=("Ржавый и старый на вид кассовый аппарат, словно чей-то хранитель, неподвижно стоит на своем посту. "
        "За все это время он ни разу не сдвинулся, за что ему, как полагается, вручили бы "
        "какой нибудь орден, будь он в мире обслуживающих машин."),
        loot_pool="low_tier_foodshop",
        events_pool=[(LootEventFactory("Вы замечаете, как на кассе что-то лежит."), 6),
                     (NothingEventFactory("Кассовый аппарат на месте. - улыбаясь, произносите вы."), 4)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Вы проверяете всевозможные ящички на наличие мелочи.")},
        next_locations={"к прилавкам": "shop #1 inside#2", "выйти": ["exit", "town"]})
        ,    

        # СВАЛКА, МУСОРНЫЙ РАЙОН ПЕРВОГО УРОВНЯ
    "junk street": LocationTemplate(
        key="junk_street",
        tags=set(["junk", "street"]),
        enter_message=("По мере продвижения, в ваш нос ударяет резкий запах тухлятины. "
                       "Вы останавливаетесь и видите перед собой картину: старая, заброшенная улица, "
                       "заваленная мусором, хламом и другой мерзкой субстанцией. "
                       "Природу некоторых объектов вы определить не можете. "
                       "Ваши глаза начинают слезиться от невыносимого запаха гнили. "),
        desk=(("Вы искренне не понимаете, что такого должно произойти, чтобы превратить "
               "это место в настолько плачевное состояние. Очевидно, в далеком прошлом эта улица служила порядку и чистоте. "
               "Вдалеке виднеется спортивная площадка, а по периметру двора расположилось несколько "
               "заваленных мусором автомобилей.")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 3), 
                     (LootEventFactory("Ваше внимание кое-что привлекает..."), 1), 
                     (NothingEventFactory("-Ну и вонь... - невольно произносите вы вслух. "), 7)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(),
                 "обыскать": Search("Вы решаете пошариться по мусору...")},
        next_locations={"к машинам": "junk car", "к площадке": "junk sports ground", "поскорее уйти": ["town"]})
        ,
    "junk car": LocationTemplate(
        key="junk_car",
        tags=set(["junk", "car"]),
        enter_message=("Вы подходите поближе к одной и старых машин. Резкий запах сероводорода снова "
        "бьет вам в нос."),
        desk=(("Перед вами старая легковушка, марку которой уже невозможно определить. Краска "
        "полностью облезла, и ее корпус теперь напоминает старое, ржавое корыто. Все стекла выбиты, оставив "
        "только покрытые какой-то мутной пленкой осколки. Запашок, исходящий от этой машины,"
        " напоминает вам смесь тухлых яиц, старого бензина и мертвечины. Вам кажется, что ничего полезного вы "
        "тут не найдете...")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 2), 
                     (LootEventFactory("Под машиной что-то есть..."), 4), 
                     (NothingEventFactory("Интуиция подсказывает вам, что ничего полезного вы тут не найдете."), 4)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(),
                 "обыскать": Search("Вы решили тщательно обыскать эту машину.")},
        next_locations={"дальше": ["junk"]})
        ,
    "junk yard": LocationTemplate(
        key="junk_yard",
        tags=set(["junk"]),
        enter_message=("Запах гнили становится все выразительнее. Вы понимаете, что вас начинает подташнивать. "
                       "Вы останавливаетесь перед огромной стеной мусора. Настолько массивной, что, кажется " \
                       "ее размер можно сравнить с жилой пятиэтажкой. "),
        desk=(("Эта мусорная стена вряд-ли возникла просто так. Ее структура уже говорит о том, "
        "что над ней кто-то изрядно поработал. И не один. От объема этой структуры вам становится не по себе. "
        "Очевидно, что дальше никак не пройти. Перед вами стоит выбор: свернуть налево, где, по видимости, "
        "выход на дорогу. или завернуть за здание, где вас может ждать что угодно.")),
        loot_pool="equip_low_tier",
        events_pool=[(FightEventFactory(), 7), 
                     (LootEventFactory("Тут что-то есть..."), 1), 
                     (NothingEventFactory("- Что за чертовщина? - произносите вы. "), 2)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(),
                 "обыскать": Search("Вам стало интересно, что вы сможете найти в этой мусорной куче?")},
        next_locations={"направо": ["road"], "за здание": ["town"]})
        ,
    "junk sports ground": LocationTemplate(
        key="junk_sports_ground",
        tags=set(["junk"]),
        enter_message=("Вы выходите на замусоренную спортивную площадку."),
        desk=(("Вы понимаете, что тут нет ничего интересного. Заброшенные и ржавые тренажеры, турники и груда мусора - " \
        "все это лишь отголоски прошлого. Турники, если и выдержат ваш вес, оставят на выших руках темную ржавчину. " \
        "Тренажеры полностью пришли в негодность - взглянуть только на этот велотренажер, у которого отвалились педали. " \
        "Куча мусора: пакетов, жестяных банок, разбитого стекла и прочего стройматериала словно говорят вам, что " \
        "тут искать нечего."
        "Перед вами выбор: пойти дальше или завернуть за ближайшее здание.")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 2), 
                     (LootEventFactory("У ваших ног валяется что-то металлическое."), 3), 
                     (NothingEventFactory("..."), 5)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(),
                 "обыскать": Search("Вы решаете пройтись по мусору.")},
        next_locations={"дальше": ["junk"], "завернуть": ["road"]})
        ,

        # ОБЫЧНАЯ ДОРОГА ПЕРВОГО УРОВНЯ
    "road#1": LocationTemplate(
        key="road#1",
        tags=set(["road"]),
        enter_message=("Вы оказались на дороге. "),
        desk=(("Дорога, ведущая вдаль. За дорогой виднеется заросшее поле из высокой, желтой травы. " \
        "Дальше по дороге находится несколько зданий. Ваше зрение не позволяет вам разглядеть, что " \
        "за конкретно это здания. Перед вами три пути: двигаться дальше по дороге, в попытках найти "
        "что-то полезное; пойти к зданиям, в надежде наткнуться на необвалившийся вход, или просто пойти в "
        "неизведанное поле, где вас может поджидать что угодно?")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 3), 
                     (NothingEventFactory("-Развилка. - замечаете вы. "), 7)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Вы прошлись взглядом по тропинке, на которой стоите.")},
        next_locations={"в поле": ["grassfield#1"], "дальше по дороге": ["road"], "к зданиям": ["buildings"]})
        ,
    "road#2": LocationTemplate(
        key="road#2",
        tags=set(["road"]),
        enter_message=("Вы двигаетесь по дороге. Перед вами открываются виды пустых, безжизненных улиц: "
        "разрушенные, обвалившиеся здания; мертвые, заваленные хламом площадки; серые, потрескавшиеся тропы, "
        "ведущие в неизвестность.\nВы останавливаетесь, и замечаете вдалеке структуру, напоминающую "
        "заброшенный магазин."),
        desk=(("Справа вы можете разглядеть нечто, похожее на аллею (когда-то), проходяющую параллельно вам. "
        "Сейчас это просто черные, гнилые пни, выстроенные в ряд. Видимо, древесина сейчас на вес золота. "
        "Дальше по дороге виднеются все такие же пустые, безжизненные виды улиц и старых жилых монолитов. "
        "Отдельного внимания заслуживает заброшенный магазинчик в конце перекрестка, на удивление сохранившийся "
        "в достойном виде.")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 2), 
                     (NothingEventFactory("Убийственная тишина эхом раздается по городу..."), 8)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move()},
        next_locations={"к магазину": ["shop"], "дальше по дороге": "road#3", "на аллею": "alley#1"})
        ,
    "road#3": LocationTemplate(
        key="road#3",
        tags=set(["road"]),
        enter_message=("Потрескавшийся асфальт под вами издает характерный хруст. Эта " \
        "дорога выглядит особенно дряхлой. Чем дальше вы продвигаетесь, тем сильнее заметен масштаб разрушений."),
        desk=(("Старая, изношенная, местами провалившаяся асфальтная дорога предстала перед вами. "
        "При передвижении по ней можно услышать едва уловимый, сухой треск. Вдали вы замечаете, как здания "
        "становятся все более покосившимися, а улицы наполняются завалами.")),
        loot_pool="",
        events_pool=[(FightEventFactory(), 2), 
                     (NothingEventFactory("Треск асфальта напоминает вам звук ломающихся старых костей."), 8)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move()},
        next_locations={"идти дальше": ["road", "ruin"], "свернуть на перекрестке": "road#4"})
        ,
    "road#4": LocationTemplate(
        key="road#4",
        tags=set(["road"]),
        enter_message=("Дорога. Вы продолжаете идти по дороге. Вы проходите перекресток за перекростком, улица за улицей, "
        "пока не останавливаетесь. Вы стоите на развилке. Один из путей впереди привлекает ваше внимание."),
        desk=(("Ваш глаз падает на одну из дорог, ведущую глубоко в недра зарослей. Вы замечаете, как "
        "массивные, темно-зеленые стебли пробиваются из толстого слоя асфальта, словно из-под мягкой земли. "
        "Стебель за стеблем, переплетаясь с дорожными столбами и зданиями, они уходят куда-то далеко, вдаль. "
        "Приглядевшись, вы видите, как дорога вдалеке становится зеленее.")),
        loot_pool="",
        events_pool=[(FightEventFactory(), 2), 
                     (NothingEventFactory("Вы обращаете внимание на едва уловимое движение этих стержней..."), 8)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move()},
        next_locations={"в заросли": "overgrown road", "свернуть": ["road"]})
        ,
        # ЗАРОСШАЯ ДОРОГА
    "overgrown road": LocationTemplate(
        key="overgrown_road",
        tags=set(["road", "overgrown"]),
        enter_message=("Вы продолжаете путь по дороге и с каждым шагом зелень вокруг становится всё агрессивнее."),
        desk=("Дорога постепенно сдаётся под натиском природы. Массивные тёмно-зелёные стебли и толстые лианы проросли"
        " сквозь асфальт, разрывая его на куски. Переплетённые между собой стволы и ветви образуют живые арки над головой, "
        "через которые с трудом пробивается серый свет. Чем дальше вы идёте, тем сильнее ощущение, что дорога здесь больше "
        "не принадлежит человеку. Она стала частью чего-то большего, живого и неумолимого."),
        loot_pool="",
        events_pool=[(FightEventFactory(), 2), 
                     (NothingEventFactory("..."), 5)],
        enemy_pool=[("dog", 4), ("big_rat", 4), ("leaf_crawler", 4)],
        actions={"переместиться": Move()},
        next_locations={"дальше в заросли": ["overgrown", "road"], "в переулок": ["overgrown, lane"]})
        ,
    "overgrown road#1": LocationTemplate(
        key="overgrown_road#1",
        tags=set(["road", "overgrown"]),
        enter_message=("Вы идете дальше по дороге, углубляясь в заросли."),
        desk=("Чем дальше вы проходите вглубь, тем интереснее становится местная флора. Вы замечаете, как "
        "перед вами появляются неизвестные до этого виды растений - причудливой, интересной, своеобразной формы. "
        "Если раньше это были лианы и стебли, то теперь большинство растений приобретает необычную, практически "
        "иноземную форму листвы. Сложные узоры, многогранники и фракталы - все это будоражит."),
        loot_pool="equip_low_tier",
        events_pool=[(FightEventFactory(), 2), 
                     (NothingEventFactory("..."), 5)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move(), 
                 "обыскать": Search("Вам стало интересно, что же может скрываться за зарослями...")},
        next_locations={"вглубь дороги": ["overgrown", "road"], "завернуть": ["overgrown"]})
        ,
    "overgrown road#2": LocationTemplate(
        key="overgrown_road#2",
        tags=set(["road", "overgrown"]),
        enter_message=("Вы двигаетесь по зарослям. Путь становится затруднительнее. "
        "Длинная, цепучая лоза под ногами заставляет делать каждый шаг медленно и осторожно. "),
        desk=("Вы замечаете, как массивные, огромные зеленые столбы уходят далеко ввысь, переплетаясь в воздухе между собой, "
        "образуя арки. По мере продвижения арки становятся все ближе друг к другу, а свет, проходящий через них,"
        "тускнеет."),
        loot_pool="",
        events_pool=[(FightEventFactory(), 7), 
                     (NothingEventFactory("..."), 3)],
        enemy_pool=[("dog", 3), ("leaf_crawler", 5), ("thorny_loach", 3)],
        actions={"переместиться": Move()},
        next_locations={"вглубь дороги": ["overgrown", "road"], "завернуть": ["overgrown"]})
        ,
    "overgrown street": LocationTemplate(
        key="overgrown_street",
        tags=set(["overgrown"]),
        enter_message=("Вы выходите на открытую местность. Огромные, толстые стебли уходят далеко ввысь, прикрывая " \
        "доступ к свету, и оставляя массивную тень. Вам стала любопытна природа происхождения этих " \
        "гигантских растительных столбов. У вас появилась мысль."),
        desk=("Улица выглядит особенно живой. Удивительные виды растений, образуя гармонию, полностью заполонили собой "
        "все пространранство. Всеразличные папоротники, лианы и стебли прорастают вдоль и поперек дорог, проламывая под "
        "собой бетон и асфальт. Полуразрушенные здания, обвитые лианами, в трещинах которых прорастала другая зелень, "
        "выглядили так, будто это место - произведение искусства какого-то художника."),
        loot_pool="",
        events_pool=[(FightEventFactory(), 7), 
                     (NothingEventFactory("..."), 3)],
        enemy_pool=[("leaf_gnawer", 2), ("leaf_crawler", 4), ("thorny_loach", 4)],
        actions={"переместиться": Move()},
        next_locations={"найти выход": ["overgrown", "road"], "подойти к столбам": ["overgrown"]})
        ,
        # ЗАРОСЛИ ПЕРВОГО УРОВНЯ / 
    "overgrown lane": LocationTemplate(
        key="overgrown_lane",
        tags=set(["overgrown", "lane"]),
        enter_message=("Вы оказались в заросшем переулке. Неизвестный вид растений "  
                        "проростал сквозь бетонные стены. Место казалось оживленным."),
        desk=(("Удивительный вид растений, сумевший победить холодный нрав бетонных стен, "
               "решил действовать по своим правилам. Довольно узкий на вид переулок между "
               "двумя зданиями заполнился восхитительным зеленым ковром. "
               "\nПриблизившись, вы сумели разглядеть структуру этих растений: " 
               "Их тонкие на вид стебли переплетались между собой, а по всей его длине "
               "выходили мягкие волосатые пучки.")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 2), 
                     (LootEventFactory("Вы что-то замечаете под своими ногами."), 2), 
                     (NothingEventFactory(""), 6)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move()},
        next_locations={"дальше": ["overgrown", "town"]})
        ,
    "overgrown crossroad": LocationTemplate(
        key="overgrown_crossroad",
        tags=set(["overgrown"]),
        enter_message=("Вы вышли на перекресток, заросший тем же видом растений. "  
                        "Вы видите, что зелени стало больше, а бетонные стены полностью скрылись под ней."),
        desk=(("Становится ясно, что этот вид растений, не просто каким-то чудесным образом "
               "смог выжить в суровых условиях разрушенного города, но и активно распространяется, "
               "заполняя собой абсолютно все. Перед вам стоит выбор: продолжать идти вперед, углубляясь в заросли," 
               "или может свернуть налево, где, судя по виду, есть открытая местность? А может " 
               "стоит пойти направо, где виднеется выход на дорогу?")),
        loot_pool="garbage",
        events_pool=[(FightEventFactory(), 4),
                     (LootEventFactory("Вы обо что-то спотыкаетесь."), 2), 
                     (NothingEventFactory("Вы замечаете, что заросли впереди " \
                                          "вас преобретают глубокий темно-зеленый оттенок."), 4)],
        enemy_pool=[("dog", 4), ("big_rat", 10)],
        actions={"переместиться": Move()},
        next_locations={"вперед": ["overgrown"], "налево": "junk street", "направо": ["road"]})
        ,
    
    "grassfield#1": LocationTemplate(
        key="grassfield#1",
        tags=set(set(["grassfield#1"])),
        enter_message=("""Вы выходите на огромное поле высокой жёлтой травы. Стебли, высохшие и жёсткие, 
        доходят вам до груди и тихо шуршат даже при слабом ветре. Земля под ногами 
        потрескалась от долгой засухи, а воздух наполнен пылью и запахом сухого сена."""),
        desk=("Вы стоите посреди бескрайнего поля желтой травы. Стебли достигают вашей груди. "
        "Они сухие, жёсткие и слегка колючие, при каждом шаге громко шуршат, выдавая ваше местоположение. "
        "Серое небо висит низко, а тусклое солнце едва пробивается сквозь вечную дымку, окрашивая всё вокруг в жёлто-серые тона."),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("Где-то вдалеке трава движется не так, как должна."), 7),
                     (LootEventFactory("Под ногами вы замечаете что-то странное..."), 3)],
        enemy_pool=[],
        actions={"переместиться": Move()},
        next_locations={"двигаться дальше": ["grassfield"]})
        ,
    "grassfield#2": LocationTemplate(
        key="grassfield#2",
        tags=set(set(["grassfield"])),
        enter_message=("Вы продолжаете пробиваться сковзь густую, сухую и желтую траву."),
        desk=("Вы стоите посреди бескрайнего поля желтой травы. Стебли достигают вашей груди. "
        "Они сухие, жёсткие и слегка колючие, при каждом шаге громко шуршат, выдавая ваше местоположение... "),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("Где-то вдалеке трава движется не так, как должна."), 5),
                     (LootEventFactory("Вы смотрите под ноги."), 3),
                     (FightEventFactory(), 2)],
        enemy_pool=[("stalk_rat", 3), ("colosnik", 1), ("big_rat", 7)],
        actions={"переместиться": Move()},
        next_locations={"двигаться дальше": ["grassfield"]})
        ,
    "grassfield#3": LocationTemplate(
        key="grassfield#3",
        tags=set(set(["grassfield"])),
        enter_message=("""Перед вами раскинулось бескрайнее поле высокой жёлтой травы. Стебли сухие и колючие, они 
                       скрывают всё, что ниже пояса. Ветер гуляет по полю, а трава иногда 
                       шевелится так, будто в ней кто-то есть."""),
        desk=("Вы оказались в сердце огромного поля высокой жёлтой травы. Стебли здесь особенно густые и "
        "сухие, они шелестят на ветру, создавая постоянный фоновый шум. "
        "Вы идёте уже долго, но окружающий пейзаж почти не меняется. "),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("..."), 4),
                     (LootEventFactory("Внизу что-то есть..."), 3),
                     (FightEventFactory(), 3)],
        enemy_pool=[("big_rat", 5), ("stalk_rat", 3), ("colosnik", 2)],
        actions={"переместиться": Move()},
        next_locations={"идти вперед": ["grassfield"]})
        ,
    "grassfield#4": LocationTemplate(
        key="grassfield#4",
        tags=set(set(["grassfield"])),
        enter_message=("""Это место начинает вас утомлять. Создается ощущение, что вы ходите по кругу.
                       Пейзаж не меняется уже долгое время."""),
        desk=("Трава вокруг вас постепенно редеет. Высокие стебли сменяются более низкими и редкими пучками. В "
        "воздухе появился новый запах — не только сухой травы, "
        "но и чего-то другого, более сырого и живого. Вы почти уверены, что выход уже совсем близко."),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("Ветер в мгновение становится сильнее."), 2),
                     (LootEventFactory("Краем глаза вы замечаете что-то новое."), 2),
                     (FightEventFactory(), 6)],
        enemy_pool=[("big_rat", 4), ("stalk_rat", 4), ("colosnik", 3)],
        actions={"переместиться": Move()},
        next_locations={"продолжать идти": "grassfield#5"})
        ,
    "grassfield#5": LocationTemplate(
        key="grassfield#5",
        tags=set(set(["grassfield#5"])),
        enter_message=("""Вы двигаетесь по бескрайнему сухому полю. Счет времени был потерян уже давно - вы 
                       не знаете, сколько тут находитесь."""),
        desk=("Вдалеке виднеются городские пейзажи. Вы понимаете, что выход где-то рядом. "),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("..."), 3),
                     (LootEventFactory("Вы обращаете внимание под ноги."), 2),
                     (FightEventFactory(), 5)],
        enemy_pool=[("big_rat", 4), ("stalk_rat", 5), ("colosnik", 2)],
        actions={"переместиться": Move()},
        next_locations={"двигаться дальше": "grassfield#6"})
        ,
    "grassfield#6": LocationTemplate(
        key="grassfield#6",
        tags=set(set(["grassfield#6"])),
        enter_message=("""После долгого блуждания по жёлтому морю травы вы наконец замечаете 
                       изменения. Трава становится ниже, видимость улучшается. На горизонте уже 
                       чётко виднеется тёмная линия — край поля. Вы почти вышли."""),
        desk=("Поле высокой жёлтой травы... Вы уже перестали удивляться этому однообразию. "
        "Сухие стебли шуршат вокруг, пыль поднимается при каждом шаге и медленно оседает на одежде. "
        "Небо над головой всегда серое, солнце едва пробивается сквозь вечную дымку, а горизонт сливается с жёлтой массой травы. "
        "Здесь легко потерять не только путь, но и ощущение "
        "времени. Кажется, что это поле может длиться вечно."),
        loot_pool="grassfield",
        events_pool=[(NothingEventFactory("Наконец-то - произносите вы."), 6),
                     (LootEventFactory("Вы кое-что замечаете."), 1),
                     (FightEventFactory(), 3)],
        enemy_pool=[("dog", 7), ("stalk_rat", 3), ("colosnik", 1)],
        actions={"переместиться": Move()},
        next_locations={"идти вперед": ["special_road"]})
        ,
    "special road#1": LocationTemplate(
        key="special_road#1",
        tags=set(set(["special_road"])),
        enter_message=("""Вы наконец-то вышли из этого адового круговорота... Продолжение следует"""),
        desk=("..."),
        loot_pool="",
        events_pool=[(NothingEventFactory("..."), 7),
                     (FightEventFactory(), 3)],
        enemy_pool=[("dog", 7), ("stalk_rat", 3), ("colosnik", 1)],
        actions={"переместиться": Move()},
        next_locations={"идти вперед": "grassfield#6"})
        ,
    "special road#2": LocationTemplate(
        key="special_road#2",
        tags=set(set(["special_road"])),
        enter_message=("""Вы наконец-то вышли из этого адового круговорота... Продолжение следует"""),
        desk=("..."),
        loot_pool="",
        events_pool=[(NothingEventFactory("..."), 7),
                     (FightEventFactory(), 3)],
        enemy_pool=[("dog", 7), ("stalk_rat", 3), ("colosnik", 1)],
        actions={"переместиться": Move()},
        next_locations={"идти вперед": "grassfield#6"})
        ,
    }    







