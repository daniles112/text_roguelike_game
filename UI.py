from dataclasses import dataclass
import re
#интерфейс

class Colors:

    RESET = "\033[0m"
    BOLD = "\033[1m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"


    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    LIGHT_ORANGE = "\033[38;5;214m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"

    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"


RARITY_COLORS = {
    "garbage": Colors.GRAY,
    "common": Colors.RESET,
    "uncommon": Colors.BRIGHT_GREEN,
    "rare": Colors.BRIGHT_BLUE,
    "epic": Colors.BRIGHT_MAGENTA,
    "legendary": Colors.BRIGHT_RED,
}


COLORS = {
    "black": Colors.BLACK,
    "red": Colors.RED,
    "green": Colors.GREEN,
    "gray": Colors.GRAY,
    "cyan": Colors.CYAN,
    "magenta": Colors.BRIGHT_MAGENTA
}


@dataclass
class GameMessage:
    parts: RichText
    sound: str | None = None
    delay: float = 0.3



@dataclass
class TextPart:
    text: str
    color: str | None = None
    bold: bool = False



class RichText:

    def __init__(self):
        self.parts = []

    
    def add(self, text, color=None, bold=False):
        self.parts.append(TextPart(text, color, bold))
        return self



def simple_wrap_in_gamemessage(text, bold=False):
    return GameMessage(
        RichText().add(text=text, bold=bold)
    )




def color_text(text: str, color: str) -> str:
    return f"{color}{text}{Colors.RESET}"


def health_color(hp: int, max_hp: int) -> str:
    percent = hp / max_hp * 100

    if percent > 85:
        return Colors.BRIGHT_GREEN
    elif percent > 70:
        return Colors.GREEN
    elif percent > 55:
        return Colors.BRIGHT_YELLOW
    elif percent > 45:
        return Colors.YELLOW
    elif percent > 35:
        return Colors.LIGHT_ORANGE
    elif percent > 15:
        return Colors.RED
    else:
        return Colors.BRIGHT_RED
    
    

def print_colored(text: str, color: str = "", bold: bool = False):
    style = Colors.BOLD if bold else ""
    return f"{style}{color}{text}{Colors.RESET}"



def strip_ansi(text: str) -> str:
    """Удаляет ANSI escape-коды (цвета) из строки"""
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)



def visible_length(text: str) -> int:
    """Возвращает видимую длину строки (без кодов цвета)"""
    return len(strip_ansi(text))


def wrap_text(text: str, width: int = 52) -> list:
    """
    Переносит текст по словам, не разрывая их.
    Возвращает список строк.
    """
    if not text:
        return [""]

    paragraphs = text.split('\n')
    lines = []
    
    for paragraph in paragraphs:
        if not paragraph.strip():
            lines.append("")
            continue
            
        current_line = []
        for word in paragraph.split():
            if len(" ".join(current_line) + " " + word) > width and current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                current_line.append(word)
        if current_line:
            lines.append(" ".join(current_line))
    
    return lines