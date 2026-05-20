from effects import EffectApply, PoisonEffect, BleedEffect, CorrosionEffect, RegenEffect, EFFECT_NAMES
from UI import RARITY_COLORS, Colors, color_text, visible_length, wrap_text
from random import randint


class Item:
    def __init__(self, name, types, description, cost, rarity, use_effect=None, is_consumable=False, stackable=True):
        self.name = name
        self.types = types
        self.description = description
        self.cost = cost
        self.rarity = rarity
        self.use_effect = use_effect   # функция
        self.is_consumable = is_consumable
        self.stackable = stackable

    def use(self, actor):
        if not self.use_effect:
            return "Этот предмет нельзя использовать."
        return self.use_effect(actor)
    
    #def __str__(self):
        #return self.name
    def show_item(self):
        rarity_color = RARITY_COLORS.get(self.rarity, Colors.RESET)
        width = 58
        lines = []

        # === Верхняя рамка ===
        lines.append("╔" + "═" * width + "╗")
        lines.append("║" + color_text(self.name.center(width), rarity_color) + "║")
        lines.append("╠" + "═" * width + "╣")

        # === Тип и редкость ===
        lines.append(f"║ Тип: {self.types.upper().ljust(width - 7)} ║")
        
        item_rarity = ITEMS_RARITY.get(self.rarity, "неизвестно").upper()
        colored_rarity = color_text(item_rarity, rarity_color)

        visible_len = visible_length(colored_rarity)
        padding = (width - 12) - visible_len  

        rarity_line = f"║ Редкость: {colored_rarity}{' ' * padding} ║"
        lines.append(rarity_line)
        
        lines.append("╠" + "═" * width + "╣")

        # === Описание ===
        desc_lines = wrap_text(self.description, width - 4)
        for chunk in desc_lines:
            lines.append("║ " + chunk.ljust(width - 2) + " ║")

        # === Дополнительные секции (переопределяются в дочерних классах) ===
        lines.extend(self._get_extra_info(width))

        # === Нижняя рамка ===
        lines.append("╚" + "═" * width + "╝")

        return "\n".join(lines)
    

    def _get_extra_info(self, width: int) -> list:
        """Переопределяется в дочерних классах"""
        return []
    

    def wrap_in_frame(self,
                      left_upper="╔",
                      side_hor="═",
                      side_ver="║",
                      right_upper="╗",
                      left_lower="╚",
                      right_lower="╝",
                      quantity=1):
        
        result = []
        result.append(left_upper + side_hor * (len(self.name) + 2) + right_upper)
        result.append(f"{side_ver} " + self.name + f" {side_ver}")
        result.append(left_lower + side_hor * (len(self.name) + 2) + right_lower)

        if quantity > 1:
            result[0] += side_hor * (len(str(quantity)) + 3) + right_upper
            result[1] += f" x{quantity} " + side_ver
            result[2] += side_hor * (len(str(quantity)) + 3) + right_lower



        rarity_color = RARITY_COLORS.get(self.rarity, Colors.RESET)

        return color_text("\n".join(result), color=rarity_color)



    def __str__(self):
        return self.wrap_in_frame()

    
    



class HealItem(Item):
    def __init__(self, name, description, cost, rarity, heal_amount=0, clear_effects=None, buffs=None, types="Расходник"):
        super().__init__(name, types, description, cost, rarity, use_effect=self.heal, 
                         is_consumable=True, stackable=True)
        self.clear_effects = clear_effects or []
        self.buffs = buffs or []
        if isinstance(heal_amount, tuple):
            self.heal_amount = heal_amount
        else:   
            self.heal_amount = heal_amount


    def heal(self, actor):
        result = []

        if self.heal_amount:

            if isinstance(self.heal_amount, tuple):
                heal = randint(self.heal_amount[0], self.heal_amount[1])
            else:
                heal = self.heal_amount

            actor.hp = min(actor.max_hp, actor.hp + heal)
            result.append(f"{actor.name} восстановил {heal} здоровья. Текущее: {actor.print_hp()}.")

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

        return "\n".join(result)
    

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
        
        return "\n".join(result)
    
    
    def _get_extra_info(self, width: int) -> list:
        lines = []
        lines.append("╠" + "═" * width + "╣")

        if isinstance(self.heal_amount, tuple):
            heal = f"{self.heal_amount[0]}-{self.heal_amount[1]}"
        else:
            heal = self.heal_amount

        if heal != 0:
            lines.append(f"║   • Лечение: {heal}".ljust(width) + " ║")

        if self.clear_effects:
            for eff in self.clear_effects:
                if isinstance(eff, tuple):
                    eff_name, amount = eff
                    lines.append(f"║   Ослабляет {eff_name.lower()} на {amount} ед.".ljust(width) + " ║")
                else:
                    lines.append(f"║   Полностью снимает {eff.lower()}".ljust(width) + " ║")

        return lines




class EquipItem(Item):
    def __init__(self, name, description, cost, rarity, slot, stats, effects=None, types="Снаряжение"):
        super().__init__(name, types, description, cost, rarity, is_consumable=False, stackable=False)
        self.slot = slot
        self.stats = stats or {}
        self.effects = effects or []


    def _get_extra_info(self, width: int) -> list:
        lines = []
        lines.append("╠" + "═" * width + "╣")
        lines.append("║ Характеристики:".ljust(width) + " ║")

        for stat, value in self.stats.items():
            stat_name = {"armor": "Защита", "damage": "Урон"}.get(stat, stat)
            lines.append(f"║   • {stat_name}: {value}".ljust(width) + " ║")

        lines.extend(self._get_effects_section(width))
        return lines


    def _get_effects_section(self, width: int) -> list:
        if not self.effects:
            return []
        lines = []
        lines.append("╠" + "═" * width + "╣")
        lines.append("║ Эффекты:".ljust(width) + " ║")
        for effect in self.effects:
            if hasattr(effect, 'effect_cls'):
                effect_name_key = effect.effect_cls.__name__.replace("Effect", "")
                effect_name = EFFECT_NAMES.get(effect_name_key, "Неизвестный эффект")
                lines.append(f"║   • {effect_name} ({effect.chance}% шанс)".ljust(width) + " ║")
        return lines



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


    def _get_extra_info(self, width: int) -> list:
        lines = super()._get_extra_info(width)  # наследуем статы от EquipItem
        if self.armor_pen > 0:
            lines.append(f"║   • Пробивание: {self.armor_pen}".ljust(width) + " ║")
        
        return lines




ITEMS = {
    "rusty_plate": Item(name="Металлическая пластина",
                            description="Ржавая, металлическая пластина. " \
                            "Полезного мало, но коррозия еще не полностью ее поглотила. " \
                            "Может, получиться сдать ее на металл?",
                            cost=1,
                            rarity="garbage",
                            types="Хлам"
                            )
                            ,
    "metal_wire": Item(name="Металлическая проволока",
                            description="Прочная, частично ржавая металлическая проволока, "
                            "длиной где-то 3 метра. " \
                            "Неаккуратно смотана в моток.",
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
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 30 ед. здоровья. "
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
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15 ед. здоровья. ",
                            cost=2,
                            rarity="common",
                            heal_amount=15)
                            ,
    "sprats_can": HealItem(name="Шпроты в масле",
                            description="Плоская консерва шпротов. На этикетке - стайка серебряных рыбок. " \
                            "Все надписи стерты, содержимое не прочитать. Будто оно не очевидно." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 10 ед. здоровья. ",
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
                            "\nКалорийность составляет около 320–330 ккал на 100 граммов."
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 30 ед. здоровья. ",
                            cost=3,
                            rarity="uncommon",
                            heal_amount=30)
                            ,
    "crumbs": HealItem(name="Сухари ржаные",
                            description="Небольшая упаковка ржаных сухарей со вкусом красной икры. " \
                            "Надпись на упаковке: 'Сухоешки'. Деликатес? Однозначно." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 7 ед. здоровья. ",
                            cost=2,
                            rarity="common",
                            heal_amount=7)
                            ,
    "dry_sorrel": HealItem(name="Сухой щавель",
                            description="Немного сухой, пожелтевший от недостатка влаги стебель щавеля. " \
                            "Листьев немного, но в них сохранились остатки влаги. Обладает целебными свойствами." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 8-15 ед.",
                            cost=1,
                            rarity="common",
                            heal_amount=(8, 15))
                            ,
    "wormwood_root": HealItem(name="Корень полыни",
                            description="Горький, сухой корень полыни с жёлтым оттенком. " \
                            "Пахнет резко и неприятно, но съедобен." \
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 15-25 ед. здоровья. Снимает легкое отравление.",
                            cost=3,
                            rarity="uncommon",
                            heal_amount=(15, 25),
                            clear_effects=[("Отравление", 2)])
                            ,
    "fleshy_fruit": HealItem(name="Мясистый плод",
                            description="Мясистый, сладко-пахнущий шаровидный плод бордового оттенка. " \
                            "Запах, исходящий от него, чем-то напоминает вам ежевику. После употребления " \
                            "во рту появляется привкус железа." 
                            "\nИСПОЛЬЗОВАНИЕ: Восстанавливает 20 ед. здоровья. Восстанавливает еще 20 ед. "
                            "здоровья в течение 4 ходов.",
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
                            "Острый, как игра и твердый, как дерево." ,
                            cost=3,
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
                            cost=8,
                            rarity="rare",
                            damage=10,
                            armor_pen=20,
                            effects=[EffectApply(BleedEffect, chance=50, duration=3)]
                            )
                            ,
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
                            effects=[EffectApply(PoisonEffect, chance=20, duration=3)]
                            )
                            ,
    "test_weapon": Weapon(name="TEST WEAPON",
                            description="TESTTESTTESTT ESTTESTT ESTTESTTESTT ESTTES TTESTTEST" 
                            "TESTTESTTESTTES TTESTTESTTES TTESTTESTTEST TESTTESTTESTTESTTEST" 
                            "TESTTESTT ESTTESTTEST TESTTESTTESTT ESTTESTTESTTEST TESTTESTTEST" 
                            "TESTTESTTE STTES TTES TTESTTE STTESTTESTTESTTEST TESTTESTTE STTEST" 
                            "TESTTES TTESTTESTTE STTESTTESTTESTT ESTTESTTES TTESTTESTTESTTEST" 
                            "TES TTESTT ESTTES TTESTTES TTESTTE STTESTTESTTESTT ESTT ESTTESTTEST" 
                            "TESTTEST TESTTESTT ESTTESTT ESTTESTTES TTESTTESTTE STTESTTE STTEST",
                            cost=7,
                            rarity="legendary",
                            damage=8,
                            armor_pen=0,
                            effects=[EffectApply(BleedEffect, chance=100, duration=3)]
                            )
        }




ITEMS_RARITY = {
    "garbage": "мусор",
    "common": "обычная",
    "uncommon": "ценная",
    "rare": "редкая",
    "epic": "уникальная",
    "legendary": "исключительная"
}