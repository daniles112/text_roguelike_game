from effects import EFFECT_NAMES
import pygame
from gamemessage import GameMessage, simple_wrap_in_gamemessage, TextPart, RichText
import colors as COLORS_MODULE
from settings import *
from colors import *
from enum import Enum




LOG_RECT = pygame.Rect(25, 25, 650, 450)

INFO_RECT = pygame.Rect(700, 50, 220, 200)

LOCATIONS_RECT = pygame.Rect(375, 500, 220, 0)

OBJECTS_RECT = pygame.Rect(700, 375, 220, 0)

ITEM_DESCRIPTION_RECT = pygame.Rect(360, 80, 300, 420)

INVENTORY_RECT = ""

ITEM_INVENTORY_RECT = pygame.Rect(65, 0, 250, 35)

EQUIPMENT_SLOTS = [
    ("ГОЛОВА", "helmet"),
    ("ОДЕЖДА", "body"),
    ("ОРУЖИЕ", "weapon")
]



STATUS_NAME = {"stable": "СТАБИЛЕН", 
          "injured": "РАНЕН",
          "strong_injured": "ТЯЖЕЛЫЕ ПОВРЕЖДЕНИЯ",
          "predeath": "ПРИ СМЕРТИ",
          "death": "МЕРТВ"}



ITEMS_RARITY_NAMES = {
    "garbage": "мусор",
    "common": "обычная",
    "uncommon": "ценная",
    "rare": "редкая",
    "epic": "уникальная",
    "legendary": "исключительная"
}



# ШРИФТЫ
big_font = FONT_BIG
font = FONT_MAIN
small_font = FONT_SMALL


# ЗАКЕШИРОВАННЫЙ ТЕКСТ
class TextCache:
    def __init__(self, font):
        self.font = font
        self.cache = {}

    def get_text(self, text, color=TEXT, antialias=False):
        key = (text, color, antialias)

        if key not in self.cache:
            self.cache[key] = self.font.render(text, antialias, color)

        return self.cache[key]

# ЗАКЕШИРОВАННЫЙ ТЕКСТ
text_cache_small = TextCache(small_font)
text_cache_main = TextCache(font)
text_cache_big = TextCache(big_font)



class Button:

    def __init__(self, 
                 text, 
                 command, 
                 x,
                 y, 
                 width=160, 
                 height=30, 
                 hotkey=None, 
                 center=True,
                 disposable=False,
                 turn_off=False):
        
        self.text = text
        self.command = command
        self.hotkey = hotkey
        self.center = center
        self.disposable = disposable
        self.turn_off = turn_off
        self.clicked_once = False

        self.rect = pygame.Rect(x, y, width, height)
        self._cached_font = None
        self._text_surface = None
        self._text_surface_hover = None
        self._text_surface_done = None
        self._hotkey_surface = None

        self.hotkey_name = None
        if self.hotkey:
            key_name = pygame.key.name(self.hotkey).upper()
            if key_name == "ESCAPE":
                key_name = "ESC"
            self.hotkey_name = key_name


    def _ensure_surfaces(self, font):
        if self._cached_font is font and self._text_surface is not None:
            return

        self._cached_font = font
        self._text_surface = font.render(self.text, False, TERMINAL_GREEN)
        self._text_surface_hover = font.render(f">>  {self.text}", False, DIM_GREEN)
        self._text_surface_done = font.render(self.text, False, DIM_GREEN)

        if self.hotkey_name:
            self._hotkey_surface = font.render(f"[{self.hotkey_name}]", False, TERMINAL_GREEN)
        else:
            self._hotkey_surface = None


    def draw(self, screen, font, pressed_keys):
        self._ensure_surfaces(font)

        if (self.disposable and self.clicked_once) or self.turn_off:
            rendered = self._text_surface_done

            if self.center:
                text_rect = rendered.get_rect(center=self.rect.center)
                screen.blit(rendered, text_rect)
                cross_text(text_rect, screen)

                return
        
            else:
                text_rect = rendered.get_rect(center=(self.rect.centerx+10, self.rect.centery))
                screen.blit(rendered, text_rect)
                cross_text(text_rect, screen)

                return


        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        hotkey_pressed = self.hotkey is not None and pressed_keys[self.hotkey]

        if hovered or hotkey_pressed:
            rendered = self._text_surface_hover
        else:
            rendered = self._text_surface

        text_rect = rendered.get_rect(center=self.rect.center)

        if self.center:
            screen.blit(rendered, text_rect)
            hotkey_text_location = (text_rect.right+20, text_rect.y)
        else:
            screen.blit(rendered, (self.rect.x+10, self.rect.y))
            hotkey_text_location = (self.rect.left-25, self.rect.y)

        if self._hotkey_surface:
            screen.blit(self._hotkey_surface, hotkey_text_location)

    def clicked(self, pos):
        return self.rect.collidepoint(pos)



class ScrollableArea:

    def __init__(self, rect):
        self.rect = rect
        self.scroll_offset = 0

    
    def get_visible_content(self, content_lines, line_height):

        max_visible_lines = max(0, (self.rect.height - 130) // line_height)

        max_offset = max(0, len(content_lines) - max_visible_lines)

        self.scroll_offset = min(max(self.scroll_offset, 0), max_offset)

        visible = content_lines[self.scroll_offset:self.scroll_offset + max_visible_lines]

        return visible

    
    def update_scroll(self, delta):
        self.scroll_offset += delta
        self.scroll_offset = max(0, self.scroll_offset)
    



def prepare_visible_log(log, max_width):

    visual_lines = []

    if len(log) > 150:
        log[:] = log[-150:]

    for gamemessage in log:
        visual_lines.extend(wrap_gamemessage(gamemessage, FONT_MAIN, max_width))

    return visual_lines



def normalize_messages(messages):
    """Преобразует любой формат вывода в список GameMessage"""
    if isinstance(messages, GameMessage):
        return [messages]
    elif isinstance(messages, str):
        return [simple_wrap_in_gamemessage(messages)]
    elif isinstance(messages, list):
        normalized = []
        for item in messages:
            normalized.extend(normalize_messages(item))
        return normalized
    else:
        return [simple_wrap_in_gamemessage(str(messages))]







def wrap_text(text, font, max_width):

    result = []

    paragraphs = text.split("\n")

    for paragraph in paragraphs:

        words = paragraph.split()

        current = ""

        for word in words:

            test = current + word + " "
            width = font.size(test)[0]

            if width <= max_width:
                current = test

            else:
                result.append(current)
                current = word + " "

        if current:
            result.append(current)

    return result



def wrap_gamemessage(gamemessage, font, max_width):

    def resolve_color(col):
        if not col:
            return TEXT
        if isinstance(col, tuple):
            return col
        if isinstance(col, str):
            try:
                return getattr(COLORS_MODULE, col.upper())
            except AttributeError:
                return TEXT
        return TEXT

    def to_parts(obj):
        if isinstance(obj, GameMessage):
            return obj.parts.parts
        if isinstance(obj, RichText):
            return obj.parts
        if isinstance(obj, TextPart):
            return [obj]
        if isinstance(obj, (list, tuple)):
            parts = []
            for item in obj:
                if isinstance(item, TextPart):
                    parts.append(item)
                else:
                    parts.append(TextPart(str(item), TEXT))
            return parts
        return [TextPart(str(obj), TEXT)]

    raw_parts = to_parts(gamemessage)

    lines = []
    current_line = []
    current_text = ""

    def flush_line():
        nonlocal current_line, current_text
        if current_line:
            lines.append(current_line)
            current_line = []
            current_text = ""

    for pi, part in enumerate(raw_parts):
        text = str(part.text)
        color = resolve_color(part.color)
        bold = part.bold

        # add space after part (except last one)
        if pi < len(raw_parts) - 1 and text and not text.endswith(" "):
            text += " "

        segments = text.split("\n")
        for si, segment in enumerate(segments):

            if not segment and si < len(segments) - 1:
                flush_line()
                continue
            
            words = segment.split(" ")

            for wi, word in enumerate(words):
                if not word:
                    continue
                
                token = word + (" " if wi < len(words) - 1 else "")
                test = current_text + token
                width = font.size(test)[0]

                if width <= max_width or not current_line:
                    current_line.append(TextPart(token, color, bold))
                    current_text += token
                else:
                    flush_line()
                    current_line.append(TextPart(token, color, bold))
                    current_text = token
            
            if si < len(segments) - 1:
                flush_line()

    if current_line:
        flush_line()

    return lines




def draw_window(screen):

    screen.fill(BG)

    pygame.draw.rect(screen, PANEL, LOG_RECT)

    pygame.draw.rect(screen, BORDER, LOG_RECT, width=2)




def draw_inventory(screen, inventory, font, small_font, selected_index, scroller: ScrollableArea):

    screen.fill(BG)

    # Заголовок
    title = font.render("ИНВЕНТАРЬ", False, TEXT)
    screen.blit(title, (435, 20))

    item_rect = ITEM_INVENTORY_RECT

    inv_rect = pygame.Rect(50, 25, item_rect.width+26, 474)

    pygame.draw.rect(screen, PANEL, inv_rect)
    pygame.draw.rect(screen, BORDER, inv_rect, width=2)

    y = 40

    for i, slot in enumerate(inventory.slots):

        item_rect = pygame.Rect(item_rect.x, y, item_rect.width, item_rect.height)

        if slot.item:
            rarity_enum = Rarity(slot.item.rarity)
            rarity_color = RARITY_COLORS.get(rarity_enum, TEXT_DARK)

            item_font = slot.item.display_font_size
            name_text = item_font.render(slot.item.name, False, rarity_color)

            # Количество предмета
            if slot.quantity > 1:   
                quantity_text = small_font.render(f"x{slot.quantity}", False, TEXT)
                quantity_rect = pygame.Rect(item_rect.right, y, 35, 35)

                pygame.draw.rect(screen, BG, quantity_rect)
                pygame.draw.rect(screen, BORDER, quantity_rect, width=1)

                text_rect = quantity_text.get_rect(center=quantity_rect.center)
                screen.blit(quantity_text, text_rect)
            
        else:
            name_text = font.render("— Пусто —", False, TEXT_DARK)

        if i == selected_index:

            pygame.draw.rect(screen, BG_LIGHT, item_rect)

            pygame.draw.rect(screen, TEXT, item_rect, width=3)

            # рисуем правые панели (описание и характеристики)
            draw_item_description(screen, slot.item, font, small_font, scroller)
            draw_item_details(screen, slot.item, font, small_font)
        
        else:
            pygame.draw.rect(screen, BG, item_rect)
            pygame.draw.rect(screen, TEXT_DARK, item_rect, width=1)

        name_text_rect = name_text.get_rect(center = item_rect.center)

        screen.blit(name_text, name_text_rect)

        y += 45






def draw_messages(screen, game, font, scroll_offset):

    log = game.log

    max_width = LOG_RECT.width - 50
    line_height = 35
    max_visible_lines = max(0, (LOG_RECT.height - 50) // line_height)

    if getattr(game, '_log_dirty', True):
        game._cached_log_lines = prepare_visible_log(log, max_width)
        game._log_dirty = False

    all_lines = list(game._cached_log_lines)

    visible_parts = game.typewriter.get_visible_part()
    if visible_parts:
        all_lines.extend(wrap_gamemessage(visible_parts, font, max_width))

    max_offset = max(0, len(all_lines) - max_visible_lines)

    if getattr(game.typewriter, 'current_gamemessage', None):
        scroll_offset = max_offset
    else:
        scroll_offset = min(max(scroll_offset, 0), max_offset)

    visible = all_lines[scroll_offset:scroll_offset + max_visible_lines]

    y = LOG_RECT.y + 25

    for i, line in enumerate(visible):
        x = LOG_RECT.x + 25

        is_last_visible_line = i == len(visible) - 1 and scroll_offset == max_offset
        have_current = getattr(game.typewriter, 'current_gamemessage', None)
        last_finished = getattr(game.typewriter, 'last_finished', None)
        cursor = ""

        if have_current and is_last_visible_line and not game.typewriter.finished:
            cursor = "█"
            
        elif last_finished and game.log and game.log[-1] is last_finished and is_last_visible_line:
            if pygame.time.get_ticks() % 1000 < 500:
                cursor = "█"

        for fi, fragment in enumerate(line):
            fragment_text = fragment.text
            fragment_color = fragment.color if fragment.color is not None else TEXT

            if cursor and fi == len(line) - 1:
                fragment_text += cursor

            rendered = font.render(fragment_text, False, fragment_color)
            screen.blit(rendered, (x, y))
            x += rendered.get_width()

        y += line_height

    if scroll_offset != max_offset:
        
        if pygame.time.get_ticks() % 1000 < 500:
            arrow = small_font.render("V", False, TEXT)
            screen.blit(arrow, (LOG_RECT.center[0], LOG_RECT.bottom - 40))

    draw_scroll_bar(screen, 
                    LOG_RECT, 
                    len(all_lines), 
                    len(visible),
                    scroll_offset)






def draw_text(screen, text, font, x, y, max_width=850):

    wrapped = wrap_text(text, font, max_width)

    for line in wrapped:

        text = font.render(line, False, TEXT)

        screen.blit(text, (x, y))

        y += 35



def draw_info_panel(screen, entity, font, small_font, x, y, enemy=False):

    panel = pygame.Rect(x, y, 220, 285)

    pygame.draw.rect(screen, PANEL, panel)

    pygame.draw.rect(screen, BORDER, panel, width=2)

    if not entity:
        return

    # HEALTHBAR
    max_hp = entity.max_hp
    current_hp = entity.hp

    bar_width = 184
    bar_height = 24

    ratio = current_hp / max_hp

    ratio = entity.hp / entity.max_hp

    if ratio > 0.75:
        color = GREEN
        status = STATUS_NAME["stable"]

    elif ratio > 0.50:
        color = YELLOW
        status = STATUS_NAME["injured"]

    elif ratio > 0.35:
        color = ORANGE
        status = STATUS_NAME["strong_injured"]

    else:
        color = RED
        status = STATUS_NAME["predeath"]

    hp_rect = pygame.Rect(x+18, y+14, bar_width, bar_height)

    pygame.draw.rect(screen, BG, hp_rect)
    pygame.draw.rect(screen, color, hp_rect, width=1)

    max_hp_chunks = int(ratio * 20)

    padding = 22
    for _ in range(max_hp_chunks):

        rect = pygame.Rect(x+padding, y+18, 5, 16)

        padding += 9

        pygame.draw.rect(screen, color, rect)


    if enemy:
        color_title = RED
    else:
        color_title = TEXT

    name = font.render(f"—[ {entity.name} ]—", False, color_title)
    
    name_rect = name.get_rect(center=panel.center)

    screen.blit(name, (name_rect[0],y-35))

    hp_text = font.render(f"[{entity.hp}/{entity.max_hp}]",
                          False, 
                          color)

    hp_text_rect = hp_text.get_rect(center=hp_rect.center)

    screen.blit(hp_text, (hp_text_rect[0], y+35))

    # STATUS/EFFECTS
    effect_text = small_font.render(f"Состояние: \n[{status}]", False, TEXT)
    screen.blit(effect_text, (x+15, y+70))

    effect_text = small_font.render(f"Эффекты:", False, TEXT)
    screen.blit(effect_text, (x+15, y+130))

    if entity.effects:
        add = 25
        for i, effect in enumerate(entity.effects):

            effect_text = small_font.render(f"{effect.name} x{effect.duration}", False, TEXT_DARK)

            indent = y + 130 + add

            if indent > panel.bottom - 50:
                effect_text =  small_font.render(f"И еще {len(entity.effects[i:])}...", False, TEXT_DARK)

                # ВЫЧИСЛЯЕМ ЦЕНТР ТЕКСТА В СООТВЕТСТИИ С ЦЕНТРОМ ПАНЕЛИ
                effect_text_center = effect_text.get_rect(center = panel.center)

                screen.blit(effect_text, (effect_text_center[0], indent))
                break

            screen.blit(effect_text, (x+15, indent))

            add += 25



def draw_equipment(screen, player, font, small_font, selected_equipment_index, scroller: ScrollableArea):

    screen.fill(BG)

    # Заголовок
    title = font.render("ЭКИПИРОВКА", False, TEXT)
    screen.blit(title, (435, 20))

    # Левая панель — слоты
    left_panel = pygame.Rect(50, 25, 280, 320)
    pygame.draw.rect(screen, PANEL, left_panel)
    pygame.draw.rect(screen, BORDER, left_panel, width=2)

    slot_rects = []
    
    y = 45
    for i, (name, slot_key) in enumerate(EQUIPMENT_SLOTS):
        item = player.equipment.slots[slot_key]
        rect = pygame.Rect(70, y, 240, 80)
        slot_rects.append(rect)

        # Подсветка выбранного слота
        if i == selected_equipment_index:
            pygame.draw.rect(screen, (BG_LIGHT), rect)
            pygame.draw.rect(screen, (TEXT), rect, width=3)
        else:
            pygame.draw.rect(screen, BG, rect)
            pygame.draw.rect(screen, (TEXT_DARK), rect, width=1)

        # Название слота
        slot_text = font.render(name, False, TEXT_DARK)
        screen.blit(slot_text, (80, y + 4))
        pygame.draw.line(screen, (TEXT_DARK), (80, y + 40), (220, y + 40), width=2)

        # Предмет
        if item:
            rarity_enum = Rarity(item.rarity)
            rarity_color = RARITY_COLORS.get(rarity_enum, TEXT_DARK)

            item_text = small_font.render(item.name, False, rarity_color)
            screen.blit(item_text, (80, y + 44))

        else:
            empty_text = font.render("— Пусто —", False, TEXT_DARK)
            screen.blit(empty_text, (80, y + 40))

        y += 100

    equipment_keys = {0: "helmet", 1: "body", 2: "weapon"}

    equipment_key = equipment_keys[selected_equipment_index]
    item = player.equipment.slots[equipment_key]

    # рисуем правые панели (описание и характеристики)
    draw_item_description(screen, item, font, small_font, scroller)

    draw_item_details(screen, item, font, small_font)

    # Общие характеристики
    base_damage = player.base_damage
    total_damage = player.get_damage()
    bonus_damage = total_damage - base_damage

    base_armor = player.get_base_armor()
    total_armor = player.get_armor()
    bonus_armor = total_armor - base_armor

    stats_panel = pygame.Rect(50, 360, 280, 140)

    pygame.draw.rect(screen, PANEL, stats_panel)
    pygame.draw.rect(screen, BORDER, stats_panel, width=2)


    title = font.render("СТАТИСТИКА", False, TEXT)

    screen.blit(title, (70, 365))

    pygame.draw.line(screen, TEXT_DARK, (70, 400), (250, 400), width=3)

    label = font.render("Урон:", False, TEXT)

    value = font.render(f"{total_damage}", False, TEXT)

    bonus = small_font.render(f"(+{bonus_damage})", False, TEXT_DARK)
    
    screen.blit(label, (70, 405))
    screen.blit(value, (210, 405))
    screen.blit(bonus, (250, 410))    

    label = font.render("Броня:", False, TEXT)

    value = font.render(f"{total_armor}", False, TEXT)

    bonus = small_font.render(f"({bonus_armor:+})", False, TEXT_DARK)

    screen.blit(label, (70, 435))
    screen.blit(value, (210, 435))
    screen.blit(bonus, (250, 440))

    



def draw_item_description(screen, item, font, small_font, scroller: ScrollableArea):
    """Отрисовка описания предмета в правой панели"""
    
    # Правая панель — описание выбранного предмета
    right_panel = ITEM_DESCRIPTION_RECT
    pygame.draw.rect(screen, PANEL, right_panel)
    pygame.draw.rect(screen, BORDER, right_panel, width=2)

    if not item:
        return

    rarity_enum = Rarity(item.rarity)
    rarity_color = RARITY_COLORS.get(rarity_enum, (255, 0, 0))
    
    # Название + редкость
    name_font = item.display_font_size
    name_text = name_font.render(item.name, False, DIM_GREEN)
    screen.blit(name_text, (right_panel.x+15, right_panel.y+8))

    # Редкость
    rarity_text = font.render(ITEMS_RARITY_NAMES.get(item.rarity, "Неизвестно").upper(), False, rarity_color)
    screen.blit(rarity_text, (right_panel.x+15, right_panel.y + 40))


    # Описание
    desc_y = right_panel.y + 120
    desc_title = font.render("Описание:", False, TEXT)

    screen.blit(desc_title, (right_panel.x+15, desc_y-35))
    
    # Окно описания + скролл область
    description_rect = pygame.Rect(right_panel.x+10, desc_y, right_panel.width-20, right_panel.height - 130)
    pygame.draw.rect(screen, BG, description_rect)
    pygame.draw.rect(screen, BORDER, description_rect, width=1)

    line_height = 25

    wrapped_desc = wrap_text(item.description, small_font, max_width=280)

    visible_desc = scroller.get_visible_content(wrapped_desc, line_height=25)

    for line in visible_desc:

        desc_surface = small_font.render(line, False, TEXT)
        screen.blit(desc_surface, (right_panel.x+15, desc_y))
        desc_y += line_height

        if scroller.scroll_offset < len(wrapped_desc) - len(visible_desc):
            if pygame.time.get_ticks() % 1000 < 500:
                arrow = small_font.render("V", False, TEXT)
                screen.blit(arrow, (right_panel.center[0], right_panel.bottom-28))

    draw_scroll_bar(screen, 
                    description_rect, 
                    len(wrapped_desc), 
                    len(visible_desc), 
                    scroller.scroll_offset)




def draw_item_details(screen, item, font, small_font):
    """Отрисовка подробной информации о предмете в правой панели"""

    right_panel = pygame.Rect(680, 80, 280, 420)
    pygame.draw.rect(screen, PANEL, right_panel)
    pygame.draw.rect(screen, BORDER, right_panel, width=2)

    if not item:
        return
    elif hasattr(item, "is_unknown"):

        if item.is_unknown:
            question_mark = font.render("?", False, TEXT)
            screen.blit(question_mark, (right_panel.center[0], right_panel.center[1]))

            return
    
    # Правая панель — характеристики выбранного предмета

    # Характеристики
    stat_y = right_panel.y + 10

    if hasattr(item, 'stats') and item.stats:
        stats_title = font.render("Характеристики:", False, (255, 200, 100))
        screen.blit(stats_title, (right_panel.x + 20, stat_y))
        stat_y += 34

        for stat, value in item.stats.items():
            stat_name = {"damage": "Урон", "armor": "Защита"}.get(stat, stat.capitalize())
            stat_text = font.render(f"• {stat_name}: {value}", False, TEXT)
            screen.blit(stat_text, (right_panel.x + 20, stat_y))
            stat_y += 34

    # Лечение (для расходников)

    if (hasattr(item, 'heal_amount')
        and (isinstance(item.heal_amount, tuple) or item.heal_amount > 0)):

        effect_title = font.render("Эффекты:", False, (80, 160, 230))

        if isinstance(item.heal_amount, tuple):
            heal_text = font.render(f"• Лечение: {item.heal_amount[0]}-{item.heal_amount[1]} ОЗ", False, (100, 255, 100))

        else:
            heal_text = font.render(f"• Лечение: {item.heal_amount} ОЗ", False, (100, 255, 100))

        screen.blit(effect_title, (right_panel.x + 20, stat_y))

        stat_y += 34

        screen.blit(heal_text, (right_panel.x + 20, stat_y))

    # Дополнительные свойства (для оружия)
    if hasattr(item, 'armor_pen') and item.armor_pen > 0:
        pen_text = font.render(f"• Пробивание брони: {item.armor_pen}", False, (255, 180, 100))
        screen.blit(pen_text, (right_panel.x + 20, stat_y))
        stat_y += 34

    # Эффекты
    if hasattr(item, 'effects') and item.effects:
        stat_y += 20
        effect_title = font.render("Шанс статуса:", False, (255, 100, 100))
        screen.blit(effect_title, (right_panel.x + 20, stat_y))
        stat_y += 34

        for effect in item.effects:
            if hasattr(effect, 'effect_cls'):
                eff_name = EFFECT_NAMES.get(
                    effect.effect_cls.__name__.replace("Effect", ""), 
                    "Неизвестный эффект"
                )
                eff_text = font.render(f"• {eff_name}", False, (255, 150, 150))

                chance_text = small_font.render(f"({effect.chance}% шанс)", False, TEXT)

                screen.blit(eff_text, (right_panel.x + 20, stat_y))

                screen.blit(chance_text, (right_panel.x + 34, stat_y+30))

                stat_y += 60

                


def draw_next_locations(screen, buttons):

    x = LOCATIONS_RECT.x
    y = LOCATIONS_RECT.y
    width = LOCATIONS_RECT.width
    heigth = len(buttons) * 45

    text_surf = text_cache_main.get_text("ПЕРЕЙТИ:", TEXT_DARK)

    screen.blit(text_surf, (x, y))



def draw_objects(screen):
    x = OBJECTS_RECT.x
    y = OBJECTS_RECT.y

    text_surf = text_cache_main.get_text("ОБЪЕКТЫ:", TEXT_DARK)
    screen.blit(text_surf, (x+25, y-25))



"""
def draw_location_debug_info(screen, location, font, small_font, x, y, width=650):

    if not location:
        return

    panel = pygame.Rect(x, y, width, 130)
    pygame.draw.rect(screen, PANEL, panel)
    pygame.draw.rect(screen, BORDER, panel, width=2)

    lines = []
    lines.append("DEBUG: ЛОКАЦИЯ")
    lines.append(f"key: {getattr(location, 'key', getattr(location, 'uid', 'unknown'))}")
    if hasattr(location, 'tags'):
        tags = location.tags if isinstance(location.tags, (list, set, tuple)) else [location.tags]
        lines.append(f"tags: {', '.join(sorted(tags))}")
    if hasattr(location, 'search_data'):
        lines.append(f"searched: {location.search_data.get('searched')}")
    if hasattr(location, 'actions'):
        if isinstance(location.actions, dict):
            lines.append(f"actions: {', '.join(location.actions.keys())}")
        else:
            lines.append(f"actions: {location.actions}")

    lines.append("переходы:")
    for name, value in location.next_locations.items():
        lines.append(f"  {name} -> {value}")

    draw_y = y + 10
    for line in lines:
        text_surface = small_font.render(line, False, TEXT)
        screen.blit(text_surface, (x + 10, draw_y))
        draw_y += 22
"""

    

def cross_text(text_rect, screen):

    start_pos = (text_rect.left - 3, text_rect.centery + 1)
    end_pos = (text_rect.right + 3, text_rect.centery + 1)

    pygame.draw.line(screen, DIM_GREEN, start_pos, end_pos, width=3)



def draw_buttons(buttons, screen, font, pressed_keys):

    for button in buttons:

        button.draw(screen, font, pressed_keys)





def draw_scroll_bar(screen, rect, total_lines, visible_lines, scroll_offset):

    if total_lines <= visible_lines:
        return
    
    track_height = rect.height - 10

    thumb_height = max(20, track_height * visible_lines // total_lines)

    thumb_y = rect.y + 5 + ((track_height - thumb_height) 
                            * scroll_offset
                            // (total_lines - visible_lines))
    
    pygame.draw.line(screen, BORDER, (rect.right+3, rect.top), (rect.right+3, rect.bottom-1), 4)

    pygame.draw.rect(screen, TERMINAL_GREEN, (rect.right+1, thumb_y, 6, thumb_height))




def get_font_size(text, max_width, start_size=34, font_path="fonts/GuildensternNbp.ttf"):

    size = start_size

    while size > 14:
        font = pygame.font.Font(font_path, size)

        if font.size(text)[0] <= max_width - 4:
            return font
        
        size -= 1

    return pygame.font.Font(font_path, 14)



def clamp_scroll_offset(lines, scroll_offset):

    max_width = LOG_RECT.width - 50
    line_height = 35
    max_visible_lines = max(0, (LOG_RECT.height - 50) // line_height)

    all_lines = prepare_visible_log(lines, max_width)
    max_offset = max(0, len(all_lines) - max_visible_lines)

    return min(max(scroll_offset, 0), max_offset)



def scroll_to_bottom(lines):
    return clamp_scroll_offset(lines, 10**9)