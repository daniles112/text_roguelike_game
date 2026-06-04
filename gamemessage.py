from dataclasses import dataclass





FAST_TEXT = 1
NORMAL_TEXT = 15
SLOW_TEXT = 30
DRAMATIC_TEXT = 60



@dataclass
class GameMessage:
    parts: RichText
    sound: str | None = None
    char_delay: float = 15
    delay: float = 0

    def __str__(self):
        return str(self.parts)



@dataclass
class TextPart:
    text: str
    color: tuple
    bold: bool = False

    def __str__(self):
        return self.text



class RichText:

    def __init__(self):
        self.parts = []

    
    def add(self, text, color=None, bold=False):
        self.parts.append(TextPart(str(text), color, bold))
        return self

    def __str__(self):
        return " ".join(str(part) for part in self.parts)





def simple_wrap_in_gamemessage(text, bold=False, color=None, char_delay=15, delay=0):
    if isinstance(text, GameMessage):
        return text

    return GameMessage(
        RichText().add(text=text, color=color, bold=bold), delay=delay, char_delay=char_delay
    )
