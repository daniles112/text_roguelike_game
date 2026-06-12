from GUI import scroll_to_bottom
from gamemessage import TextPart
import pygame


class TypeWriter:

    def __init__(self, game):
        self.game = game
        self.current_gamemessage = None
        self.current_message_text = ""
        self._part_texts = []
        self.last_finished = None
        self.queue = []
        self.visible_chars = 0
        self.max_visible_chars = 0
        self.last_char_time = 0
        self.finish_time = None


    @property
    def finished(self):
        return self.visible_chars >= self.max_visible_chars
    

    def start(self):

        if not self.queue:
            return

        self.last_finished = None

        self.current_gamemessage = self.queue[0]

        part_texts = []
        message_text = ""

        for text_part in self.current_gamemessage.parts.parts:
            pt = str(text_part.text) + " "
            part_texts.append((pt, text_part.color))
            message_text += pt

        self._part_texts = part_texts
        self.current_message_text = message_text
        self.max_visible_chars = len(message_text)
        self.visible_chars = 0

        self.last_char_time = pygame.time.get_ticks()
        self.finish_time = None


    def update(self):
        
        now = pygame.time.get_ticks()

        if self.current_gamemessage:

            if self.visible_chars < self.max_visible_chars:

                if now - self.last_char_time >= self.current_gamemessage.char_delay:

                    self.visible_chars += 1
                    self.last_char_time = now

            else:

                if self.finish_time is None:
                    self.finish_time = now

                if now - self.finish_time >= self.current_gamemessage.delay:

                    self.game.log.append(self.current_gamemessage)
                    self.game._log_dirty = True

                    self.last_finished = self.current_gamemessage

                    # clear current
                    self.current_gamemessage = None
                    self.current_message_text = ""
                    self._part_texts = []

                    self.queue.pop(0)

                    if self.queue:
                        self.start()

                    self.game.scroll_offset = scroll_to_bottom(self.game.log)


    def get_text(self):
        visible = self.current_message_text[:self.visible_chars]
        
        return visible
    

    def get_visible_part(self):

        if not self.current_gamemessage:
            return []

        remaining = self.visible_chars
        result = []

        for part_text, color in self._part_texts:
            if remaining <= 0:
                break

            take = min(len(part_text), remaining)
            visible_text = part_text[:take]
            result.append(TextPart(visible_text, color))
            remaining -= take

        return result


    
    
    def add(self, message):
        self.queue.append(message)

        if not self.current_gamemessage:
            self.start()

        
    def part_skip(self):
        self.visible_chars += 25
        
        if self.current_gamemessage:
            self.current_gamemessage.delay = 0

    
    def skip_all(self):

        for game_message in self.queue:
            self.game.log.append(game_message)

        self.game._log_dirty = True
        
        self.queue.clear()
        self.current_gamemessage = None
        self.current_message_text = ""
        self._part_texts = []
        self.visible_chars = 0
        self.max_visible_chars = 0
        self.finish_time = None

        self.last_finished = None
        
        self.game.scroll_offset = scroll_to_bottom(self.game.log)
