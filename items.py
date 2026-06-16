from effects import EffectApply, PoisonEffect, BleedEffect, CorrosionEffect, RegenEffect, EFFECT_NAMES
#from UI import RARITY_COLORS, Colors, color_text, visible_length, wrap_text
from random import randint
from gamemessage import *
from colors import *


class Item:
    def __init__(self, name, types, description, cost, rarity, use_effect=None, is_consumable=False, stackable=True):
        self.name = name
        self.types = types
        self.description = description
        self.cost = cost
        self.rarity = rarity
        self.use_effect = use_effect  # функция
        self.is_consumable = is_consumable
        self.stackable = stackable

        from GUI import get_font_size, ITEM_INVENTORY_RECT

        self.display_font_size = get_font_size(self.name, ITEM_INVENTORY_RECT.width)

    def use(self, actor):
        if not self.use_effect:
            return "Этот предмет нельзя использовать."
        return self.use_effect(actor)
    

    def __str__(self):
        return self.name
    



class HealItem(Item):
    def __init__(self,
                name,
                description, 
                cost, 
                rarity, 
                heal_amount=0, 
                is_unknown=False,
                clear_effects=None, 
                buffs=None, 
                types="Расходник"):
        
        super().__init__(name=name, 
                         types=types, 
                         description=description, 
                         cost=cost, 
                         rarity=rarity, 
                         use_effect=self.heal, 
                         is_consumable=True, 
                         stackable=True)
        
        self.clear_effects = clear_effects or []
        self.buffs = buffs or []

        if isinstance(heal_amount, tuple):
            self.heal_amount = heal_amount
        else:   
            self.heal_amount = heal_amount

        self.is_unknown = is_unknown


    def heal(self, actor):
        result = []

        if self.heal_amount:

            if isinstance(self.heal_amount, tuple):
                heal = randint(self.heal_amount[0], self.heal_amount[1])
            else:
                heal = self.heal_amount

            actor.hp = min(actor.max_hp, actor.hp + heal)
            result.append(GameMessage(
                RichText()
                .add(actor.name)
                .add("восстановил")
                .add(f"{heal} ОЗ", color=REGEN)
            ))

        if self.clear_effects:
            for cl_eff in self.clear_effects:
                if isinstance(cl_eff, str):
                    text = self.clear_effect(actor, cl_eff, amount=None)
                else:
                    eff_name, amount = cl_eff
                    text = self.clear_effect(actor, eff_name, amount=amount)
                
                if text:
                    result.append(text)

        if self.buffs:
            text = self.apply_buffs(actor)

            if text:
                result.append(text)

        return result
    

    def clear_effect(self, actor, effect_name, amount):
        for effect in actor.effects[:]: # копия списка для безопасного удаления

            if effect_name == effect.name:

                if amount is None or amount >= effect.duration:
                    effect.duration = 0
                    effect.on_remove(actor)
                    actor.effects.remove(effect)

                    return f"{actor.name} избавился от эффекта '{effect_name}'."
                
                else:
                    effect.duration -= amount
                    effect.update()

                    return f"{actor.name} ослабил {effect_name}."
                
        return ""
    

    def apply_buffs(self, actor):
        result = []
        for buff in self.buffs:
            text = buff.try_apply(actor, actor)

            if text:
                result.append(text)
        
        return result
    





class EquipItem(Item):
    def __init__(self, name, description, cost, rarity, slot, stats, effects=None, types="Снаряжение"):
        super().__init__(name, types, description, cost, rarity, is_consumable=False, stackable=False)
        self.slot = slot
        self.stats = stats or {}
        self.effects = effects or []




class Weapon(EquipItem):
    def __init__(self, 
                 name, 
                 description, 
                 cost, 
                 rarity, 
                 damage,
                 armor_pen=0,
                 crit_chance=0,
                 effects=None):
        
        super().__init__(
            name = name, 
            description = description,
            cost = cost,
            rarity = rarity,
            slot = "weapon",
            stats = {"damage": damage},
            effects = effects,
            types = "Оружие")
        
        self.damage=damage
        self.armor_pen = armor_pen
        self.crit_chance = crit_chance
        self.effects = effects or []

 



ITEMS = {
    "rusty_plate": Item(name="Металлическая пластина",
                            description="Ржавая, металлическая пластина. " \
                            "Полезного мало, но коррозия еще не полностью ее поглотила. " \
                            "Может, получится сдать ее на металл?",
                            cost=1,
                            rarity="garbage",
                            types="Хлам"
                            )
                            ,
    "metal_wire": Item(name="Металлическая проволока",
                            description="Длинный моток металлической проволоки. Местами окислилась.",
                            cost=1,
                            rarity="garbage",
                            types="Хлам"
                            )
                            ,
    "old_can": Item(name="Старая консерва",
                            description="Пустая, ржавая металлическая консерва. " \
                            "Этикетка отсутствует. Если переработать ее, можно получить " \
                            "небольшую долю полезного металла.",
                            cost=1,
                            rarity="garbage",
                            types="Хлам"
                            )
                            ,
                            
    "broken_alarm_clock": Item(name="Сломанный будильник",
                            description="Старый механический будильник с двумя звонками. "
                            "Стекло треснуло, стрелки остановились на 3:17. Может пригодиться как запчасти.",
                            cost=1,
                            rarity="garbage",
                            types="Хлам"),
    
    "glass_jar": Item(name="Стеклянная банка",
                            description="Пустая стеклянная банка с металлической крышкой. "
                            "Может пригодиться для хранения жидкостей, приготовления самодельных гранат "
                            "или просто как тара.",
                            cost=2,
                            rarity="common",
                            types="Материал"),

    "cutlery_set": Item(name="Набор столовых приборов",
                            description="Несколько вилок, ложек и тупых ножей, связанных резинкой. " \
                            "Где нибудь да пригодится.",
                            cost=1,
                            rarity="common",
                            types="Хлам"),

    "gas_lighter": Item(name="Газовая зажигалка",
                            description="Почти пустая газовая зажигалка. "
                            "Ещё пару-тройку раз сработает. Очень ценная вещь в мире, где огонь — роскошь.",
                            cost=5,
                            rarity="uncommon",
                            types="Материал"),

    "gas_can": Item(name="Канистра бензина",
                            description="Металлическая канистра с остатками бензина. "
                            "Пахнет сильно и резко.",
                            cost=8,
                            rarity="uncommon",
                            types="Материал"),

    "ragged_cloth": Item(name="Рваная ткань",
                            description="Несколько метров потрёпанной, грязной ткани. "
                            "Кто-то уже использовал её как тряпку. Тем не менее, из неё ещё можно "
                            "нарезать бинты или заплатки.",
                            cost=1,
                            rarity="common",
                            types="Материал"),

    "sharp_fang": Item(name="Острый клык",
                            description="Длинный, острый и слегка изогнутый пожелтевший клык, " \
                            "принадлежавший раньше какому-то хищнику.",
                            cost=1,
                            rarity="common",
                            types="Материал"
                            )
                            ,
    "chitin_plate": Item(name="Хитиновая пластина",
                            description="""Большая, глянцевая хитиновая пластина тёмно-зелёного 
                            цвета с металлическим отливом. Она снята с панциря крупного 
                            мутировавшего насекомого. Поверхность твёрдая, слегка ребристая. Несмотря на органическое 
                            происхождение, пластина удивительно прочная и лёгкая.""",
                            cost=2,
                            rarity="uncommon",
                            types="Материал"
                            )
                            ,
    "sturdy_vine": HealItem(name="Прочная лиана",
                            description="Длинная, эластичная и очень прочная лиана темно-зеленого цвета. " \
                            "Выдерживает невероятно большие нагрузки. Может использоваться в качестве жгута.",
                            cost=1,
                            rarity="common",
                            clear_effects=[("Кровотечение", 2)]
                            )
                            ,
    "small_medkit": HealItem(name="Маленькая аптечка",
                            description="Небольшая аптечка, рассчитанная на " \
                            "обработку неглубоких ран, порезов и прочих травм. "
                            "Инструкция прилагается."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 30 ОЗ."
                            "Снимает большинство негативных эффектов.",
                            cost=5,
                            rarity="uncommon",
                            heal_amount=30,
                            clear_effects=["Отравление", "Кровотечение", "Ослепление"])
                            ,
    "stew_can": HealItem(name="Банка тушенки",
                            description="Старая жестяная банка тушеной говядины. Этикитка выцвела и частично оторвалась. " \
                            "но надпись 'Высший сорт' еще можно разобрать. Тяжелая на вид, что свидетильствует о " \
                            "полном содержимом. Наличие надписи 'ГОСТ' на этикетке внушало доверие. Не вскрывалась."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15 ОЗ.",
                            cost=2,
                            rarity="common",
                            heal_amount=15)
                            ,
    "sprats_can": HealItem(name="Шпроты в масле",
                            description="Плоская консерва шпротов. На этикетке - стайка серебряных рыбок. " \
                            "Все надписи стерты, содержимое не прочитать. Будто оно не очевидно." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 10 ОЗ.",
                            cost=2,
                            rarity="common",
                            heal_amount=10)
                            ,
    "milk_can": HealItem(name="Сгущенка 'МЕДОВЫЙ МЕСЯЦ'",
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
                            heal_amount=30)
                            ,
    "crumbs": HealItem(name="Сухари ржаные",
                            description="Небольшая упаковка ржаных сухарей со вкусом красной икры. " \
                            "Надпись на упаковке: 'Сухоешки'. Деликатес? Однозначно." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 7 ОЗ.",
                            cost=2,
                            rarity="common",
                            heal_amount=7)
                            ,
    "pickled_cucumbers": HealItem(name="Малосольные огурчики",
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
                            ),
    "old_chocolate": HealItem(name="Старый шоколад «Алиска»",
                            description="Плитка шоколада с немного побелевшей поверхностью. "
                            "Обёртка потрёпана, но внутри шоколад ещё вполне съедобен. "
                            "Вызывает приятные воспоминания."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 25 ОЗ. Накладывает слабую регенерацию.",
                            cost=3,
                            rarity="uncommon",
                            heal_amount=25,
                            buffs=[EffectApply(RegenEffect, chance=100, power=3, duration=3)]),

    "garlic_crackers": HealItem(name="Сухарики с чесноком",
                            description="Пачка хрустящих ржаных сухариков с ярко выраженным чесночным вкусом. "
                            "Очень жирные и солёные — то, что нужно после тяжёлого дня. "
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 7 ОЗ.",
                            cost=2,
                            rarity="common",
                            heal_amount=8),

    "pickled_mushrooms": HealItem(name="Маринованные опята",
                            description="Баночка домашних маринованных опят. "
                            "В рассоле плавают специи и несколько чесночных зубчиков. "
                            "Пахнет лесом и уксусом."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 16-22 ОЗ.",
                            cost=3,
                            rarity="uncommon",
                            heal_amount=(16, 22)),

    "honey_jar": HealItem(name="Банка мёда",
                            description="Небольшая стеклянная банка с густым тёмным мёдом. "
                            "Кристаллизовался, но всё ещё ароматный и сладкий. "
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15 ОЗ. Накладывает сильную регенерацию.",
                            cost=5,
                            rarity="rare",
                            heal_amount=15,
                            buffs=[EffectApply(RegenEffect, chance=100, power=6, duration=5)]),

    "wine_bottle": HealItem(name="Бутылка вина",
                            description="Пыльная бутылка красного вина. Этикетка почти полностью оторвалась. "
                            "Вино не прокисло — чудо постапокалипсиса."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 25 ОЗ. С шансом накладывает регенерацию.",
                            cost=6,
                            rarity="rare",
                            heal_amount=20,
                            buffs=[EffectApply(RegenEffect, chance=50, power=5, duration=5)]),

    "dry_sorrel": HealItem(name="Сухой щавель",
                            description="Немного сухой, пожелтевший от недостатка влаги стебель щавеля. " \
                            "Листьев немного, но в них сохранились остатки влаги. Обладает целебными свойствами." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 8-15 ОЗ.",
                            cost=1,
                            rarity="common",
                            heal_amount=(8, 15))
                            ,
    "wormwood_root": HealItem(name="Корень полыни",
                            description="Горький, сухой корень полыни с жёлтым оттенком. " \
                            "Пахнет резко и неприятно, но съедобен." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15-25 ОЗ. Снимает легкое отравление.",
                            cost=3,
                            rarity="uncommon",
                            heal_amount=(15, 25),
                            clear_effects=[("Отравление", 2)])
                            ,
    "fleshy_fruit": HealItem(name="Мясистый плод",
                            description="Мясистый, сладко-пахнущий шаровидный плод бордового оттенка. " \
                            "Запах, исходящий от него, чем-то напоминает вам ежевику. После употребления " \
                            "во рту появляется привкус железа." 
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 20 ОЗ. Накладывает регенерацию.",
                            cost=3,
                            rarity="uncommon",
                            buffs=[EffectApply(RegenEffect, chance=100, power=5, duration=4)],
                            heal_amount=20)
                            ,
    "dry_fiber": HealItem(name="Сухое волокно",
                            description="Пучок длинных, жёстких и сухих волокон жёлтой травы. " \
                            "Стебли полностью высохли под палящим солнцем, став твёрдыми, как " \
                            "тонкая проволока. Несмотря на хрупкий вид, они обладают удивительной " \
                            "прочностью и гибкостью. Могут использоваться в качестве жгута.",
                            cost=1,
                            rarity="common",
                            clear_effects=[("Кровотечение", 2)])
                            ,
    "colos_thorn": Weapon(name="Шип Колосника",
                            description="Длинный, затвердевший шип Колосника. " \
                            "Острый, как игла и твердый, как дерево." ,
                            cost=5,
                            rarity="uncommon",
                            damage=7,
                            armor_pen=10,
                            effects=[EffectApply(BleedEffect, chance=25, duration=4)]
                            )
                            ,
    "bloody_colos_thorn": Weapon(name="Кровавый шип",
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
                            ,
    "black_berry": HealItem(name="Черная ягода",
                            description="Крупные, почти чёрные ягоды с матовым налётом.",
                            cost=1,
                            rarity="common",
                            heal_amount=5,
                            ),
    
    "red_berry": HealItem(name="Красная ягода",
                            description="Ярко-красные, почти бордовые ягоды, которые оставляют тёмные пятна на пальцах. "
                                        "Пахнут железом.",
                            cost=1,
                            rarity="common",
                            heal_amount=2,
                            buffs=[EffectApply(RegenEffect, chance=70, power=4, duration=3)],
                            clear_effects=[("Кровотечение", 2)]
                            ),

    "purple_berry": HealItem(name="Фиолетовая ягода",
                            description="Маленькие чёрно-фиолетовые ягоды с глянцевой кожицей. "
                                        "От них исходит слабый горький запах.",
                            cost=1,
                            rarity="common",
                            heal_amount=1,
                            buffs=[EffectApply(PoisonEffect, chance=85, duration=2)]
                            ),

    "yellow_berry": HealItem(name="Желтая ягода",
                            description="Ярко-жёлтые ягоды, собранные в небольшие грозди. "
                                        "Источают сладкий, почти медовый аромат.",
                            cost=1,
                            rarity="common",
                            heal_amount=10,
                            buffs=[EffectApply(PoisonEffect, chance=30, duration=2)]
                            ),

    "strange_redcap": HealItem(
        name="Странный гриб",
        description="Крупный гриб с ярко-красной шляпкой и характерными белыми пятнами. "
                    "Мякоть плотная, с лёгким сладковатым запахом. Выглядит аппетитно, "
                    "но что-то в нём вызывает лёгкое беспокойство.",
        cost=1,
        rarity="uncommon",
        heal_amount=(1, 15),
        is_unknown=True
    ),

    "strange_redcap_toxic": HealItem(
        name="Странный гриб",
        description="Крупный гриб с ярко-красной шляпкой и характерными белыми пятнами. "
                    "Мякоть плотная, с лёгким сладковатым запахом. Выглядит аппетитно, "
                    "но что-то в нём вызывает лёгкое беспокойство.",
        cost=1,
        rarity="uncommon",
        heal_amount=(1, 5),
        buffs=[EffectApply(PoisonEffect, chance=85, duration=4)],
        is_unknown=True
    ),

    "strange_redcap_psyche": HealItem(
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
    ),

    "tinder_polypore": HealItem(
        name="Трутовик",
        description="Пористый древесный гриб светло-коричневого цвета. "
                    "Хорошо известен как лучшее природное средство для разведения огня",
        cost=2,
        rarity="common",
        heal_amount=10,
        buffs=[EffectApply(PoisonEffect, chance=25, duration=2)],
        types="Расходник"
    ),

    "forest_moss": Item(
        name="Лесной мох",
        description="Пышный, мягкий лесной мох ярко-зелёного цвета. Отлично впитывает влагу",
        cost=0,
        rarity="common",
        types="Материал"
    ),

    "silver_ring": Item(
        name="Серебряное кольцо",
        description="Небольшое серебряное кольцо с потемневшим узором. " \
        "На внутренней стороне едва заметна гравировка 'Навсегда'.",
        cost=17,
        rarity="uncommon",
        types="Ценность"
    ),

    "gold_earring": Item(
        name="Золотая серьга",
        description="Маленькая золотая серьга в форме листочка. Одна из двух. Несмотря на время, золото почти не потускнело.",
        cost=35,
        rarity="rare",
        types="Ценность"
    ),

    "ruby_pendant": Item(
        name="Подвеска с рубином",
        description="Маленькая золотая подвеска с красным камнем. Камень имеет небольшой дефект, но всё равно красиво блестит.",
        cost=60,
        rarity="epic",
        types="Ценность"
    ),

    "golden_cross": Item(
        name="Золотой крестик",
        description="Небольшой золотой нательный крестик на тонкой цепочке. "
                    "Несмотря на годы, выглядит почти как новый.",
        cost=30,
        rarity="rare",
        types="Ценность"
    ),

    "ancient_coin": Item(
        name="Старинная монета",
        description="Старая потемневшая монета с едва различимым профилем.",
        cost=15,
        rarity="uncommon",
        types="Ценность"
    ),

    "emerald_ring": Item(
        name="Кольцо с изумрудом",
        description="Тонкое серебряное кольцо с маленьким зелёным изумрудом. "
                    "Камень чистый и ярко блестит даже в тусклом свете.",
        cost=55,
        rarity="epic",
        types="Ценность"
    ),
                            
    "dull_knife": Weapon(name="Затупленный нож",
                            description="Нож, который служит вам верой и правдой. " \
                            "Он у вас уже очень долгое время, и за этот промежуток " \
                            "он сильно затупился. Возможно, стоит поискать новый.",
                            cost=2,
                            rarity="common",
                            damage=5
                            )
                            ,
    "survivor_clothing": EquipItem(name="Лохмотья выжившего",
                            description="Одежда, которую вы нашли случайно. Представляет из " \
                            "себя пыльный, рваный и длинный плащ, который за " \
                            "все время ношения изрядно потаскался. Однако, со своей задачей он пока " \
                            "справляется.",
                            cost=1,
                            rarity="common",
                            slot="body",
                            stats={"armor": 3}
                            )
                            ,
    "cloth_bandage": EquipItem(name="Тканевая повязка",
                            description="Повязка на голову из прочной ткани. " \
                            "Способна согреть и защитить лицо от непогоды или пыли.",
                            cost=1,
                            rarity="common",
                            slot="helmet",
                            stats={"armor": 2}
                            )
                            ,
    "sharp_knife": Weapon(name="Острый нож",
                            description="Острый, заточенный как бритва нож. " \
                            "Способен без проблем разрезать толстый слой кожи.",
                            cost=5,
                            rarity="common",
                            damage=8,
                            armor_pen=20
                            )
                            ,
    "poisoned_knife": Weapon(name="Отравленный нож",
                            description="Нож, покрытый какой-то субстанцией. " \
                            "По запаху становится понятно, что это яд: как никак, " \
                            "в этом у вас опыт есть. С похожим запахом вы уже сталкивались.",
                            cost=7,
                            rarity="rare",
                            damage=8,
                            armor_pen=0,
                            effects=[EffectApply(PoisonEffect, chance=25, duration=3)]
                            )
                            ,
    "rusty_scissors": Weapon(name="Ржавые ножницы",
                            description="Большие портновские ножницы с ржавыми лезвиями. "
                            "Всё ещё достаточно острые, чтобы порезать ткань или что-то потоньше.",
                            cost=3,
                            rarity="common",
                            damage=6,
                            armor_pen=5),

    "rusted_machete": Weapon(name="Ржавый мачете",
                            description="Большой, тяжёлый мачете с широким лезвием. "
                            "Ржавчина покрывает большую часть клинка, но режущая кромка "
                            "всё ещё достаточно острая, чтобы рубить плоть и лёгкую броню.",
                            cost=9,
                            rarity="rare",
                            damage=10,
                            armor_pen=10,
                            effects=[EffectApply(BleedEffect, chance=30, duration=3)]),
                        
    "spiked_bat": Weapon(name="Бита с гвоздями",
                            description="Деревянная бейсбольная бита, густо утыканная ржавыми гвоздями и шурупами. "
                            "Засохшая кровь, которой она покрыта - дает явно знать, что ей часто пользовались.",
                            cost=8,
                            rarity="rare",
                            damage=13,
                            armor_pen=20),

    "kitchen_knife": Weapon(name="Кухонный нож",
                            description="Обычный кухонный нож с деревянной рукоятью. "
                            "Лезвие немного затупилось, но всё ещё вполне годится для резки.",
                            cost=4,
                            rarity="uncommon",
                            damage=7,
                            armor_pen=15),
    
    "cleaver": Weapon(name="Тесак",
                            description="Тяжёлый тесак с широким лезвием. "
                            "На обухе засохшие тёмные пятна. Отлично рубит кости и лёгкую броню.",
                            cost=10,
                            rarity="rare",
                            damage=10,
                            armor_pen=25,
                            effects=[EffectApply(BleedEffect, chance=35, duration=3)]),

    "rusty_crowbar": Weapon(name="Ржавый лом",
                            description="Тяжёлый ржавый лом. Один конец сплющен в плоскую лопатку. "
                            "Отличное оружие и инструмент для взлома ящиков и дверей.",
                            cost=6,
                            rarity="uncommon",
                            damage=9,
                            armor_pen=5),

    "old_hammer": Weapon(name="Старый молоток",
                            description="Массивный молоток с деревянной рукояткой, потемневшей от времени. "
                            "Головка слегка шатается, но всё ещё может наносить серьёзный урон.",
                            cost=4,
                            rarity="common",
                            damage=7,
                            armor_pen=10),

    "pipe_wrench": Weapon(name="Трубный ключ",
                            description="Большой разводной трубный ключ. Тяжёлый и очень прочный. "
                            "Идеально подходит для выкручивания труб и проламывания черепов.",
                            cost=6,
                            rarity="uncommon",
                            damage=8,
                            armor_pen=10),

    

    "test_weapon": Weapon(name="TEST WEAPON",
                            description="TESTTE STTESTT ESTTESTT ESTTES TTESTT ESTTES TTES TTEST" 
                            "TESTTEST TESTTES TTESTTES TTES TTESTTE STTEST TESTTESTT ESTTESTTEST" 
                            "TESTTE STT ESTTE STTEST TESTTES TTESTT ESTTESTTES TTEST TESTTEST TEST" 
                            ,
                            cost=7,
                            rarity="legendary",
                            damage=8,
                            armor_pen=0,
                            effects=[EffectApply(BleedEffect, chance=100, duration=3),
                                     EffectApply(PoisonEffect, chance=100, duration=3),
                                     EffectApply(CorrosionEffect, chance=100, duration=3)]
                            )
        }


