from actions import SkipAction, CombatAction
from actions import CombatAction
from gamemessage import *
from colors import *



class CombatIntent:

    def __init__(self, actor, action, target):
        self.actor = actor
        self.action = action
        self.target = target

        self.cancelled = False
        self.priority = getattr(action, "priority", 0)




class CombatManager:
    def __init__(self, game, player, enemy):
        self.game = game
        self.player = player
        self.enemy = enemy
        self.turn = 0


    def build_context(self):
        return {
            "game": self.game,
            "player": self.player,
            "enemy": self.enemy,
            "location": self.player.location
        }


    def start(self):
        text = []
        text.append(simple_wrap_in_gamemessage(self.enemy.desk, char_delay=FAST_TEXT, delay=200))
        text.append(simple_wrap_in_gamemessage("Начался бой!", color=RED))

        return text


    def handle_turn(self, text):
        context = self.build_context()

        result = []

        # ПОЛУЧАЕМ НАМЕРЕНИЕ ИГРОКА
        player_intent, message = self.get_player_intent(text, context)

        # ПРОВЕРКА НА ПОБЕГ
        if message:
            if isinstance(message, list):
                result.extend(message)
            else:
                result.append(message)
            if not self.player.in_fight:
                return result

        if not isinstance(player_intent, CombatIntent):
            if isinstance(player_intent, list):
                result.extend(player_intent)
            else:
                result.append(player_intent)
            return result
        
        # АКТИВАЦИЯ ЭФФЕКТОВ В НАЧАЛЕ ХОДА
        effects_text = self.process_effects_start()
        if effects_text:
            if isinstance(effects_text, list):
                result.extend(effects_text)
            else:
                result.append(effects_text)

        # ПРОВЕРКА НА СМЕРТЬ ОДНОЙ ИЗ СТОРОН
        combat_result = self.check_combat_end()

        if combat_result:
            result.extend(combat_result if isinstance(combat_result, list)
                          else [combat_result])
            
            return result

        # ПОЛУЧАЕМ НАМЕРЕНИЕ ВРАГА
        enemy_intent = self.get_enemy_intent(context)

        # СПИСОК НАМЕРЕНИЙ
        intents = [player_intent, enemy_intent]

        # СОРТИРОВКА НАМЕРЕНИЙ
        intents.sort(key=lambda i: i.priority, reverse=True)

        # ФАЗА ПОДГОТОВКИ
        prepare_text = self.prepare_phase(intents, context)
        for item in prepare_text:
            if item:
                if isinstance(item, list):
                    result.extend(item)
                else:
                    result.append(item)

        # ФАЗА ВЫПОЛНЕНИЯ ДЕЙСТВИЙ
        resolve_text = self.resolve_phase(intents, context)
        for item in resolve_text:
            if item:
                if isinstance(item, list):
                    result.extend(item)
                else:
                    result.append(item)

        # КОНЕЦ ХОДА, СНЯТИЕ ЭФФЕКТОВ
        cleanup_text = self.cleanup_phase()
        for item in cleanup_text:
            if item:
                if isinstance(item, list):
                    result.extend(item)
                else:
                    result.append(item)

        # ПРОВЕРКА НА АКТУАЛЬНОСТЬ БОЯ, ПОБЕДУ/ПОРАЖЕНИЕ ОДНОЙ ИЗ СТОРОН
        combat_result = self.check_combat_end()

        if combat_result:
            if isinstance(combat_result, list):
                result.extend(combat_result)
            else:
                result.append(combat_result)
            return result
        
        result.append(simple_wrap_in_gamemessage("Ваш ход."))

        self.turn += 1

        return result
    

    # ОБРАБОТЧИК ЭФФЕКТОВ 
    def process_effects_start(self):
        result = []

        result.append(self.player.process_effect_start())

        if self.enemy:
           result.append(self.enemy.process_effect_start())

        return result
    
    
    
    def get_player_intent(self, text, context):

        # Пропуск хода если вернулось __skip__ (при использовании предмета)
        if text == "__skip__":
            return CombatIntent(
                actor=self.player,
                action=SkipAction(),
                target=self.enemy
            ), None
        
        # Получаем результат (текст или объект CombatAction) и инфу о том, тратит ли это действие ход (spent_turn)
        result, spent_turn = self.player.take_turn(text, context)

        # если действие бесплатное (просмотр инвентаря или осмотр врага), возвращаем возвращаем сообщение
        if not spent_turn:
            return result, None

        # объект класса CombatIntent, содержащий информацию о активном действии, враге и исполнителе
        intent = CombatIntent(
            actor=self.player,
            action=result,
            target=self.enemy
        )

        # если result вернул объект CombatAction, возвращаем intent
        if isinstance(result, CombatAction):
            return intent, None
        else: # иначе заменяем действие на SkipAction() для исключения ошибок и возвращаем intent и result (сообщение)
            intent.action = SkipAction()
            return intent, result
    


    def get_enemy_intent(self, context):
        action = self.enemy.take_turn(context)

        return CombatIntent(
            actor=self.enemy,
            action=action,
            target=self.player
        )
    
    
    def prepare_phase(self, intents, context):
        result = []

        for intent in intents:

            if intent.cancelled:
                continue

            text = intent.action.prepare(intent, context)

            

            if text:
                result.append(text)
            
        return result
    

    def resolve_phase(self, intents, context):
        result = []

        for intent in intents:

            if intent.cancelled:
                continue

            if not intent.actor.is_alive:
                continue

            if not intent.target.is_alive:
                continue

            text = intent.action.resolve(intent, context)

            if text:
                result.append(text)
            
        return result
    

    def cleanup_phase(self):
        result = []

        result.append(self.player.cleanup_effects())

        if self.enemy:
            result.append(self.enemy.cleanup_effects())

        return result
    

    def check_combat_end(self):

        if not self.player.is_alive:
            self.game.change_state("game_over")

            return simple_wrap_in_gamemessage("Вы погибли.", color=RED)
        
        if not self.enemy.is_alive:

            result = []

            loot = self.enemy.on_dying(self.player)

            self.game.change_state("explore")

            self.player.in_fight = False
            self.game.current_enemy = None
            result.append(simple_wrap_in_gamemessage(f"Вы одолели противника {self.enemy.name}!", color=SYSTEM))
            self.game.combat = None
            self.enemy = None

            if loot:
                if isinstance(loot, list):
                    result.extend(loot)
                else:
                    result.append(loot)

            result.append(simple_wrap_in_gamemessage("Бой окончен."))

            return result
        
        return None
    
