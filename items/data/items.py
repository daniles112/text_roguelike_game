from ..models import *
from ..registry import ITEMS
from effects import *




ITEMS.register("rusty_plate")(
    ItemTemplate(
        cls=Item,
        name="Металлическая пластина",
        description="Ржавая, металлическая пластина. " \
                    "Полезного мало, но коррозия еще не полностью ее поглотила. " \
                    "Может, получится сдать ее на металл?",
        cost=1,
        rarity="garbage",
        types="Хлам"
                            
    )
)


ITEMS.register("metal_wire")(
    ItemTemplate(
        cls=Item,
        name="Металлическая проволока",
        description="Длинный моток металлической проволоки. Местами окислилась.",
        cost=1,
        rarity="garbage",
        types="Хлам"
                            
    )
)


ITEMS.register("old_can")(
    ItemTemplate(
        cls=Item,
        name="Старая консерва",
        description="Пустая, ржавая металлическая консерва. " \
                    "Этикетка отсутствует. Если переработать ее, можно получить " \
                    "небольшую долю полезного металла.",
        cost=1,
        rarity="garbage",
        types="Хлам"
                            
    )
)


ITEMS.register("broken_alarm_clock")(
    ItemTemplate(
        cls=Item,
        name="Сломанный будильник",
        description="Старый механический будильник с двумя звонками. "
                    "Стекло треснуло, стрелки остановились на 3:17. Может пригодиться как запчасти.",
        cost=1,
        rarity="garbage",
        types="Хлам"
    )
)


ITEMS.register("glass_jar")(
    ItemTemplate(
        cls=Item,
        name="Стеклянная банка",
        description="Пустая стеклянная банка с металлической крышкой. "
                    "Может пригодиться для хранения жидкостей, приготовления самодельных гранат "
                    "или просто как тара.",
        cost=2,
        rarity="common",
        types="Материал"
    )
)


ITEMS.register("cutlery_set")(
    ItemTemplate(
        cls=Item,
        name="Набор столовых приборов",
        description="Несколько вилок, ложек и тупых ножей, связанных резинкой. " \
                    "Где нибудь да пригодится.",
        cost=1,
        rarity="common",
        types="Хлам"
    )
)


ITEMS.register("gas_lighter")(
    ItemTemplate(
        cls=Item,
name="Газовая зажигалка",
                            description="Почти пустая газовая зажигалка. "
                            "Ещё пару-тройку раз сработает. Очень ценная вещь в мире, где огонь — роскошь.",
                            cost=5,
                            rarity="uncommon",
                            types="Материал"
    )
)


ITEMS.register("gas_can")(
    ItemTemplate(
        cls=Item,
        name="Канистра бензина",
        description="Металлическая канистра с остатками бензина. "
                    "Пахнет сильно и резко.",
        cost=8,
        rarity="uncommon",
        types="Материал"
    )
)


ITEMS.register("ragged_cloth")(
    ItemTemplate(
        cls=Item,
        name="Рваная ткань",
        description="Несколько метров потрёпанной, грязной ткани. "
                    "Кто-то уже использовал её как тряпку. Тем не менее, из неё ещё можно "
                    "нарезать бинты или заплатки.",
        cost=1,
        rarity="common",
        types="Материал"
    )
)


ITEMS.register("sharp_fang")(
    ItemTemplate(
        cls=Item,
        name="Острый клык",
        description="Длинный, острый и слегка изогнутый пожелтевший клык, " \
                    "принадлежавший раньше какому-то хищнику.",
        cost=1,
        rarity="common",
        types="Материал"             
    )
)


ITEMS.register("chitin_plate")(
    ItemTemplate(
        cls=Item,
        name="Хитиновая пластина",
        description="""Большая, глянцевая хитиновая пластина тёмно-зелёного 
                    цвета с металлическим отливом. Она снята с панциря крупного 
                    мутировавшего насекомого. Поверхность твёрдая, слегка ребристая. Несмотря на органическое 
                    происхождение, пластина удивительно прочная и лёгкая.""",
        cost=2,
        rarity="uncommon",
        types="Материал"                
    )
)


ITEMS.register("sturdy_vine")(
    ItemTemplate(
        cls=HealItem,
        name="Прочная лиана",
        description="Длинная, эластичная и очень прочная лиана темно-зеленого цвета. " \
                    "Выдерживает невероятно большие нагрузки. Может использоваться в качестве жгута.",
        cost=1,
        rarity="common",
        clear_effects=[("Кровотечение", 2)]                    
    )
)


ITEMS.register("small_medkit")(
    ItemTemplate(
        cls=HealItem,
        name="Маленькая аптечка",
        description="Небольшая аптечка, рассчитанная на " \
                    "обработку неглубоких ран, порезов и прочих травм. "
                    "Инструкция прилагается."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 30 ОЗ."
                    "Снимает большинство негативных эффектов.",
        cost=5,
        rarity="uncommon",
        heal_amount=30,
        clear_effects=["Отравление", "Кровотечение", "Ослепление"]
    )
)


ITEMS.register("stew_can")(
    ItemTemplate(
        cls=HealItem,
        name="Банка тушенки",
        description="Старая жестяная банка тушеной говядины. Этикитка выцвела и частично оторвалась. " \
                    "но надпись 'Высший сорт' еще можно разобрать. Тяжелая на вид, что свидетильствует о " \
                    "полном содержимом. Наличие надписи 'ГОСТ' на этикетке внушало доверие. Не вскрывалась."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15 ОЗ.",
        cost=2,
        rarity="common",
        heal_amount=15
    )
)


ITEMS.register("sprats_can")(
    ItemTemplate(
        cls=HealItem,
        name="Шпроты в масле",
        description="Плоская консерва шпротов. На этикетке - стайка серебряных рыбок. " \
                    "Все надписи стерты, содержимое не прочитать. Будто оно не очевидно." \
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 10 ОЗ.",
        cost=2,
        rarity="common",
        heal_amount=10
    )
)


ITEMS.register("milk_can")(
    ItemTemplate(
        cls=HealItem,
        name="Сгущенка 'МЕДОВЫЙ МЕСЯЦ'",
        description="Хорошо сохранившаяся на вид банка сгущеного молока с привлекательной " \
                    "на вид этикеткой. На обратной стороне хорошо сохранились параметры состава: " \
                    "\nмассовая доля влаги — не более 26,5%;"
                    "\nмассовая доля жира — не менее 8,5%;"
                    "\nмассовая доля сухих веществ молока — не менее 28%;"
                    "\nмассовая доля сахарозы — 43,5%." \
                    "\nКалорийность составляет около 320-330 ккал на 100 граммов."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 30 ОЗ.",
        cost=3,
        rarity="uncommon",
        heal_amount=30
    )
)


ITEMS.register("crumbs")(
    ItemTemplate(
        cls=HealItem,
        name="Сухари ржаные",
        description="Небольшая упаковка ржаных сухарей со вкусом красной икры. " \
                    "Надпись на упаковке: 'Сухоешки'. Деликатес? Однозначно." \
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 7 ОЗ.",
        cost=2,
        rarity="common",
        heal_amount=7
    )
)


ITEMS.register("pickled_cucumbers")(
    ItemTemplate(
        cls=HealItem,
        name="Малосольные огурчики",
        description="Небольшая стеклянная банка с хрустящими малосольными огурчиками. "
                    "Несмотря на потрёпанный вид и слегка помутневший рассол, огурцы выглядят "
                    "вполне съедобными. Приятный чесночно-укропный аромат пробивается даже через "
                    "металлическую крышку. Классика постапокалипсиса."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 14-20 ОЗ. "
                    "Снимает лёгкое отравление.",
        cost=3,
        rarity="uncommon",
        heal_amount=(14, 20),
        clear_effects=[("Отравление", 2)]
                            
    )
)


ITEMS.register("old_chocolate")(
    ItemTemplate(
        cls=HealItem,
        name="Старый шоколад «Алиска»",
        description="Плитка шоколада с немного побелевшей поверхностью. "
        "Обёртка потрёпана, но внутри шоколад ещё вполне съедобен. "
        "Вызывает приятные воспоминания."
        "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 25 ОЗ. Накладывает слабую регенерацию.",
        cost=3,
        rarity="uncommon",
        heal_amount=25,
        buffs=[EffectApply(RegenEffect, chance=100, power=3, duration=3)]
    )
)


ITEMS.register("garlic_crackers")(
    ItemTemplate(
        cls=HealItem,
        name="Сухарики с чесноком",
        description="Пачка хрустящих ржаных сухариков с ярко выраженным чесночным вкусом. "
                    "Очень жирные и солёные — то, что нужно после тяжёлого дня. "
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 7 ОЗ.",
        cost=2,
        rarity="common",
        heal_amount=8
    )
)


ITEMS.register("pickled_mushrooms")(
    ItemTemplate(
        cls=HealItem,
        name="Маринованные опята",
        description="Баночка домашних маринованных опят. "
                    "В рассоле плавают специи и несколько чесночных зубчиков. "
                    "Пахнет лесом и уксусом."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 16-22 ОЗ.",
        cost=3,
        rarity="uncommon",
        heal_amount=(16, 22)
    )
)


ITEMS.register("honey_jar")(
    ItemTemplate(
        cls=HealItem,
        name="Банка мёда",
        description="Небольшая стеклянная банка с густым тёмным мёдом. "
                    "Кристаллизовался, но всё ещё ароматный и сладкий. "
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15 ОЗ. Накладывает сильную регенерацию.",
        cost=5,
        rarity="rare",
        heal_amount=15,
        buffs=[EffectApply(RegenEffect, chance=100, power=6, duration=5)]
    )
)


ITEMS.register("wine_bottle")(
    ItemTemplate(
        cls=HealItem,
        name="Бутылка вина",
        description="Пыльная бутылка красного вина. Этикетка почти полностью оторвалась. "
                    "Вино не прокисло — чудо постапокалипсиса."
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 25 ОЗ. С шансом накладывает регенерацию.",
        cost=6,
        rarity="rare",
        heal_amount=20,
        buffs=[EffectApply(RegenEffect, chance=50, power=5, duration=5)]
    )
)


ITEMS.register("dry_sorrel")(
    ItemTemplate(
        cls=HealItem,
        name="Сухой щавель",
        description="Немного сухой, пожелтевший от недостатка влаги стебель щавеля. " \
                    "Листьев немного, но в них сохранились остатки влаги. Обладает целебными свойствами." \
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 8-15 ОЗ.",
        cost=1,
        rarity="common",
        heal_amount=(8, 15)
    )
)


ITEMS.register("wormwood_root")(
    ItemTemplate(
        cls=HealItem,
        name="Корень полыни",
        description="Горький, сухой корень полыни с жёлтым оттенком. " \
                    "Пахнет резко и неприятно, но съедобен." \
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15-25 ОЗ. Снимает легкое отравление.",
        cost=3,
        rarity="uncommon",
        heal_amount=(15, 25),
        clear_effects=[("Отравление", 2)]
    )
)


ITEMS.register("fleshy_fruit")(
    ItemTemplate(
        cls=HealItem,
        name="Мясистый плод",
        description="Мясистый, сладко-пахнущий шаровидный плод бордового оттенка. " \
                    "Запах, исходящий от него, чем-то напоминает вам ежевику. После употребления " \
                    "во рту появляется привкус железа." 
                    "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 20 ОЗ. Накладывает регенерацию.",
        cost=3,
        rarity="uncommon",
        buffs=[EffectApply(RegenEffect, chance=100, power=5, duration=4)],
        heal_amount=20
    )
)


ITEMS.register("dry_fiber")(
    ItemTemplate(
        cls=HealItem,
        name="Сухое волокно",
        description="Пучок длинных, жёстких и сухих волокон жёлтой травы. " \
                    "Стебли полностью высохли под палящим солнцем, став твёрдыми, как " \
                    "тонкая проволока. Несмотря на хрупкий вид, они обладают удивительной " \
                    "прочностью и гибкостью. Могут использоваться в качестве жгута.",
        cost=1,
        rarity="common",
        clear_effects=[("Кровотечение", 2)]
    )
)


ITEMS.register("colos_thorn")(
    ItemTemplate(
        cls=Weapon,
        name="Шип Колосника",
        description="Длинный, затвердевший шип Колосника. " \
                    "Острый, как игла и твердый, как дерево." ,
        cost=5,
        rarity="uncommon",
        damage=7,
        armor_pen=10,
        effects=[EffectApply(BleedEffect, chance=25, duration=4)]                   
    )
)


ITEMS.register("bloody_colos_thorn")(
    ItemTemplate(
        cls=Weapon,
        name="Кровавый шип",
        description="Шип колосника, покрытый кровью. " \
                    "Этот экземпляр отличается высокой прочностью и остротой. " \
                    "Уникальная структура этого шипа позволяет проткнуть " \
                    "даже прочную ткань." ,
        cost=9,
        rarity="rare",
        damage=10,
        armor_pen=20,
        effects=[EffectApply(BleedEffect, chance=50, duration=3)]                  
    )
)


ITEMS.register("black_berry")(
    ItemTemplate(
        cls=HealItem,
        name="Черная ягода",
        description="Крупные, почти чёрные ягоды с матовым налётом.",
        cost=1,
        rarity="common",
        heal_amount=5,                            
    )
)


ITEMS.register("red_berry")(
    ItemTemplate(
        cls=HealItem,
        name="Красная ягода",
        description="Ярко-красные, почти бордовые ягоды, которые оставляют тёмные пятна на пальцах. "
                    "Пахнут железом.",
        cost=1,
        rarity="common",
        heal_amount=2,
        buffs=[EffectApply(RegenEffect, chance=70, power=4, duration=3)],
        clear_effects=[("Кровотечение", 2)]                        
    )
)


ITEMS.register("purple_berry")(
    ItemTemplate(
        cls=HealItem,
        name="Фиолетовая ягода",
        description="Маленькие чёрно-фиолетовые ягоды с глянцевой кожицей. "
                    "От них исходит слабый горький запах.",
        cost=1,
        rarity="common",
        heal_amount=1,
        buffs=[EffectApply(PoisonEffect, chance=85, duration=2)]                 
    )
)


ITEMS.register("yellow_berry")(
    ItemTemplate(
        cls=HealItem,
        name="Желтая ягода",
        description="Ярко-жёлтые ягоды, собранные в небольшие грозди. "
                    "Источают сладкий, почти медовый аромат.",
        cost=1,
        rarity="common",
        heal_amount=10,
        buffs=[EffectApply(PoisonEffect, chance=30, duration=2)]                  
    )
)


ITEMS.register("strange_redcap")(
    ItemTemplate(
        cls=HealItem,
        name="Странный гриб",
        description="Крупный гриб с ярко-красной шляпкой и характерными белыми пятнами. "
                    "Мякоть плотная, с лёгким сладковатым запахом. Выглядит аппетитно, "
                    "но что-то в нём вызывает лёгкое беспокойство.",
        cost=1,
        rarity="uncommon",
        heal_amount=(1, 15),
        is_unknown=True
    )
)


ITEMS.register("strange_redcap_toxic")(
    ItemTemplate(
        cls=HealItem,
        name="Странный гриб",
        description="Крупный гриб с ярко-красной шляпкой и характерными белыми пятнами. "
                    "Мякоть плотная, с лёгким сладковатым запахом. Выглядит аппетитно, "
                    "но что-то в нём вызывает лёгкое беспокойство.",
        cost=1,
        rarity="uncommon",
        heal_amount=(1, 5),
        buffs=[EffectApply(PoisonEffect, chance=85, duration=4)],
        is_unknown=True
    )
)


ITEMS.register("strange_redcap_psyche")(
    ItemTemplate(
        cls=HealItem,
        name="Странный гриб",
        description="Крупный гриб с ярко-красной шляпкой и характерными белыми пятнами. "
                    "Мякоть плотная, с лёгким сладковатым запахом. Выглядит аппетитно, "
                    "но что-то в нём вызывает лёгкое беспокойство.",
        cost=2,
        rarity="rare",
        heal_amount=(1, 20),
        buffs=[
            EffectApply(RegenEffect, chance=100, power=3, duration=8),
        ],
        is_unknown=True
    )
)


ITEMS.register("tinder_polypore")(
    ItemTemplate(
        cls=HealItem,

        name="Трутовик",
        description="Пористый древесный гриб светло-коричневого цвета. "
                    "Хорошо известен как лучшее природное средство для разведения огня",
        cost=2,
        rarity="common",
        heal_amount=10,
        buffs=[EffectApply(PoisonEffect, chance=25, duration=2)],
        types="Расходник"
    )
)


ITEMS.register("forest_moss")(
    ItemTemplate(
        cls=Item,
        name="Лесной мох",
        description="Пышный, мягкий лесной мох ярко-зелёного цвета. Отлично впитывает влагу",
        cost=0,
        rarity="common",
        types="Материал"
    )
)


ITEMS.register("silver_ring")(
    ItemTemplate(
        cls=Item,
        name="Серебряное кольцо",
        description="Небольшое серебряное кольцо с потемневшим узором. " \
        "На внутренней стороне едва заметна гравировка 'Навсегда'.",
        cost=17,
        rarity="uncommon",
        types="Ценность"
    )
)


ITEMS.register("gold_earring")(
    ItemTemplate(
        cls=Item,
        name="Золотая серьга",
        description="Маленькая золотая серьга в форме листочка. Одна из двух. Несмотря на время, золото почти не потускнело.",
        cost=35,
        rarity="rare",
        types="Ценность"
    )
)


ITEMS.register("ruby_pendant")(
    ItemTemplate(
        cls=Item,
        name="Подвеска с рубином",
        description="Маленькая золотая подвеска с красным камнем. Камень имеет небольшой дефект, но всё равно красиво блестит.",
        cost=60,
        rarity="epic",
        types="Ценность"
    )
)


ITEMS.register("golden_cross")(
    ItemTemplate(
        cls=Item,
        name="Золотой крестик",
        description="Небольшой золотой нательный крестик на тонкой цепочке. "
                    "Несмотря на годы, выглядит почти как новый.",
        cost=30,
        rarity="rare",
        types="Ценность"
    )
)


ITEMS.register("ancient_coin")(
    ItemTemplate(
        cls=Item,
        name="Старинная монета",
        description="Старая потемневшая монета с едва различимым профилем.",
        cost=15,
        rarity="uncommon",
        types="Ценность"
    )
)


ITEMS.register("emerald_ring")(
    ItemTemplate(
        cls=Item,
        name="Кольцо с изумрудом",
        description="Тонкое серебряное кольцо с маленьким зелёным изумрудом. "
                    "Камень чистый и ярко блестит даже в тусклом свете.",
        cost=55,
        rarity="epic",
        types="Ценность"
    )
)


ITEMS.register("dull_knife")(
    ItemTemplate(
        cls=Weapon,
        name="Затупленный нож",
        description="Нож, который служит вам верой и правдой. " \
                    "Он у вас уже очень долгое время, и за этот промежуток " \
                    "он сильно затупился. Возможно, стоит поискать новый.",
        cost=2,
        rarity="common",
        damage=5                     
    )
)


ITEMS.register("survivor_clothing")(
    ItemTemplate(
        cls=EquipItem,
        name="Лохмотья выжившего",
        description="Одежда, которую вы нашли случайно. Представляет из " \
                    "себя пыльный, рваный и длинный плащ, который за " \
                    "все время ношения изрядно потаскался. Однако, со своей задачей он пока " \
                    "справляется.",
        cost=1,
        rarity="common",
        slot="body",
        stats={"armor": 3}               
    )
)


ITEMS.register("cloth_bandage")(
    ItemTemplate(
        cls=EquipItem,
        name="Тканевая повязка",
        description="Повязка на голову из прочной ткани. " \
                    "Способна согреть и защитить лицо от непогоды или пыли.",
        cost=1,
        rarity="common",
        slot="helmet",
        stats={"armor": 2}                  
    )
)


ITEMS.register("sharp_knife")(
    ItemTemplate(
        cls=Weapon,
        name="Острый нож",
        description="Острый, заточенный как бритва нож. " \
                    "Способен без проблем разрезать толстый слой кожи.",
        cost=5,
        rarity="common",
        damage=8,
        armor_pen=20                  
    )
)


ITEMS.register("poisoned_knife")(
    ItemTemplate(
        cls=Weapon,
        name="Отравленный нож",
        description="Нож, покрытый какой-то субстанцией. " \
                    "По запаху становится понятно, что это яд: как никак, " \
                    "в этом у вас опыт есть. С похожим запахом вы уже сталкивались.",
        cost=7,
        rarity="rare",
        damage=8,
        armor_pen=0,
        effects=[EffectApply(PoisonEffect, chance=25, duration=3)]                
    )
)


ITEMS.register("rusty_scissors")(
    ItemTemplate(
        cls=Weapon,
        name="Ржавые ножницы",
        description="Большие портновские ножницы с ржавыми лезвиями. "
                    "Всё ещё достаточно острые, чтобы порезать ткань или что-то потоньше.",
        cost=3,
        rarity="common",
        damage=6,
        armor_pen=5
    )
)


ITEMS.register("rusted_machete")(
    ItemTemplate(
        cls=Weapon,
        name="Ржавый мачете",
        description="Большой, тяжёлый мачете с широким лезвием. "
                    "Ржавчина покрывает большую часть клинка, но режущая кромка "
                    "всё ещё достаточно острая, чтобы рубить плоть и лёгкую броню.",
        cost=9,
        rarity="rare",
        damage=10,
        armor_pen=10,
        effects=[EffectApply(BleedEffect, chance=30, duration=3)]
    )
)


ITEMS.register("spiked_bat")(
    ItemTemplate(
        cls=Weapon,
        name="Бита с гвоздями",
        description="Деревянная бейсбольная бита, густо утыканная ржавыми гвоздями и шурупами. "
                    "Засохшая кровь, которой она покрыта - дает явно знать, что ей часто пользовались.",
        cost=8,
        rarity="rare",
        damage=13,
        armor_pen=20
    )
)


ITEMS.register("kitchen_knife")(
    ItemTemplate(
        cls=Weapon,
        name="Кухонный нож",
        description="Обычный кухонный нож с деревянной рукоятью. "
                    "Лезвие немного затупилось, но всё ещё вполне годится для резки.",
        cost=4,
        rarity="uncommon",
        damage=7,
        armor_pen=15
    )
)


ITEMS.register("cleaver")(
    ItemTemplate(
        cls=Weapon,
        name="Тесак",
        description="Тяжёлый тесак с широким лезвием. "
                    "На обухе засохшие тёмные пятна. Отлично рубит кости и лёгкую броню.",
        cost=10,
        rarity="rare",
        damage=10,
        armor_pen=25,
        effects=[EffectApply(BleedEffect, chance=35, duration=3)]
    )
)


ITEMS.register("rusty_crowbar")(
    ItemTemplate(
        cls=Weapon,
        name="Ржавый лом",
        description="Тяжёлый ржавый лом. Один конец сплющен в плоскую лопатку. "
                    "Отличное оружие и инструмент для взлома ящиков и дверей.",
        cost=6,
        rarity="uncommon",
        damage=9,
        armor_pen=5
    )
)


ITEMS.register("old_hammer")(
    ItemTemplate(
        cls=Weapon,
        name="Старый молоток",
        description="Массивный молоток с деревянной рукояткой, потемневшей от времени. "
                    "Головка слегка шатается, но всё ещё может наносить серьёзный урон.",
        cost=4,
        rarity="common",
        damage=7,
        armor_pen=10
    )
)


ITEMS.register("pipe_wrench")(
    ItemTemplate(
        cls=Weapon,
        name="Трубный ключ",
        description="Большой разводной трубный ключ. Тяжёлый и очень прочный. "
                    "Идеально подходит для выкручивания труб и проламывания черепов.",
        cost=6,
        rarity="uncommon",
        damage=8,
        armor_pen=10
    )
)


ITEMS.register("test_weapon")(
    ItemTemplate(
        cls=Weapon,
        name="TEST WEAPON",
        description="TESTTE STTESTT ESTTESTT ESTTES TTESTT ESTTES TTES TTEST " 
                    "TESTTEST TESTTES TTESTTES TTES TTESTTE STTEST TESTTESTT ESTTESTTEST " 
                    "TESTTE STT ESTTE STTEST TESTTES TTESTT ESTTESTTES TTEST TESTTEST TEST",
        cost=7,
        rarity="legendary",
        damage=8,
        armor_pen=0,
        effects=[EffectApply(BleedEffect, chance=100, duration=3),
                            EffectApply(PoisonEffect, chance=100, duration=3),
                            EffectApply(CorrosionEffect, chance=100, duration=3)]            
    )
)



