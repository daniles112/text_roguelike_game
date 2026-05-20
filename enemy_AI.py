from abc import ABC, abstractmethod
from random import randint, choice
from actions import EnemyAttack, Defend, HeavyAttack, PoisonStrike, CorrosionStrike, AmbushAttack




class ScoreConsideration(ABC):
    """Один фактор, который влияет на выбор действия"""
    
    @abstractmethod
    def score(self, actor, context) -> float:
        """Возвращает оценку от 0.0 до 1.0"""
        pass



class EnemyAction:
    """Действие с приоритетом и факторами"""
    
    def __init__(self, action, name: str, base_score: float=0.5):
        self.action = action
        self.name = name
        self.base_score = base_score
        self.considerations = []

    def add(self, consideration: ScoreConsideration, weight: float = 1.0):
        self.considerations.append((consideration, weight))
        return self

    def get_score(self, actor, context) -> float:
        score = self.base_score
        
        for cons, weight in self.considerations:
            considiration_score = cons.score(actor, context)
            score *= considiration_score * weight
        
        return max(0.0, min(1.0, score))



class LowHealthConsideration(ScoreConsideration):
    """Чем меньше здоровья — тем выше приоритет"""
    def score(self, actor, context):
        hp_percent = actor.hp / actor.max_hp
        return 1.0 - hp_percent  # 0.9 при 10% HP
    


class HighHealthConsideration(ScoreConsideration):
    """Чем больше здоровья — тем выше приоритет"""
    def score(self, actor, context):
        hp_percent = actor.hp / actor.max_hp
        return hp_percent 
    


class PlayerLowHealthConsideration(ScoreConsideration):
    """Чем ниже HP у цели - тем выше приоритет"""
    def score(self, actor, context):
        player = context["player"]
        hp_percent = player.hp / player.max_hp
        return 1.0 - hp_percent


class PlayerHighHealthConsideration(ScoreConsideration):
    """Чем выше HP у цели - тем выше приоритет"""
    def score(self, actor, context):
        player = context["player"]
        hp_percent = player.hp / player.max_hp
        return hp_percent
    

class PlayerHighArmorConsideration(ScoreConsideration):
    """Чем выше брони у цели - тем выше приоритет"""
    def score(self, actor, context):
        player = context["player"]
        armor_cf = player.armor / 100
        return armor_cf
    

class PlayerLowArmorConsideration(ScoreConsideration):
    """Чем ниже брони у цели - тем выше приоритет"""
    def score(self, actor, context):
        player = context["player"]
        armor_cf = player.armor / 100
        return 1 - armor_cf 
    

class FirstTurnConsideration(ScoreConsideration):
    """Только в начале боя"""

    def score(self, actor, context):
        combat = context["game"].combat

        if combat:
            turn = context["game"].combat.turn
        else:
            turn = 0

        if turn == 0:
            return 0.9
        
        return 0.1   
    

class HasPoisonEffectsConsideration(ScoreConsideration):
    """Если у цели есть отравление"""
    def score(self, actor, context):
        player = context["player"]
        if any(e.name == "Яд" for e in player.effects):
            return 0.85
        return 0.3



class CountEffectConsideration(ScoreConsideration):
    """Чем больше эффекта на цели - тем выше приоритет"""
    def __init__(self, effect_name, base_count=10):
        self.effect_name = effect_name
        self.base_count = base_count

    def score(self, actor, context):
        player = context["player"]
        for eff in player.effects:
            if eff.name == self.effect_name:
                return min(eff.duration / self.base_count, 1)
        return 0.1



class NotHasPoisonEffectsConsideration(ScoreConsideration):
    """Если у цели нет отравления"""
    def score(self, actor, context):
        player = context["player"]
        if any(e.name == "Яд" for e in player.effects):
            return 0.1
        return 0.9


class HasNegativeEffectsConsideration(ScoreConsideration):
    """Если у цели есть негативные эффекты"""
    def score(self, actor, context):
        player = context["player"]
        if any(e.name in ["Яд", "Коррозия"] for e in player.effects):
            return 0.85
        return 0.3


class RandomVariationConsideration(ScoreConsideration):
    """Небольшая случайность, чтобы ИИ не был слишком предсказуемым"""
    def score(self, actor, context):
        return randint(70, 100) / 100
    



class Behavior(ABC):

    @abstractmethod
    def choose_action(self, actor, context):
        pass



class SmartBehavior(Behavior):

    def __init__(self):
        self.actions = []

    def add_action(self, enemy_action: EnemyAction):
        self.actions.append(enemy_action)
        return self

    def choose_action(self, actor, context):
        if not self.actions:
            return None

        best_action = max(self.actions, key=lambda a: a.get_score(actor, context))
        return best_action.action



class AggressiveBehavior(Behavior):

    def choose_action(self, actor, context):
        return EnemyAttack()
    


class DefensiveBehavior(Behavior):

    def choose_action(self, actor, context):

        if actor.hp < actor.max_hp * 0.5:
            roll = randint(1, 10)
            if roll > 4:
                return Defend()
            else:
                return EnemyAttack()
        
        return EnemyAttack()
    


class BerserkBehavior(Behavior):
    def choose_action(self, actor, context):

        if actor.hp < actor.max_hp * 0.45:

            if randint(1, 10) > 3:

                return HeavyAttack()
            
        return EnemyAttack()
    


class SimpleRandomBehavior(Behavior):

    def choose_action(self, actor, context):
        if randint(0, 1):
            return EnemyAttack()
        else:
            return Defend()



class RandomBehavior(Behavior):
    def __init__(self, action_list: list):
        self.action_list = action_list

    def choose_action(self, actor, context):
        return choice(self.action_list)
    



class CautiousBehavior(Behavior):

    def choose_action(self, actor, context):
        player = context["player"]

        if player.hp < player.max_hp * 0.3 or any(e.name=="Яд" for e in player.effects):
            if randint(1, 10) > 2:
                return Defend()
            
        return EnemyAttack()



class HunterBehavior(Behavior):

    def choose_action(self, actor, context):
        player = context["player"]

        if player.hp > player.max_hp * 0.8:
            return HeavyAttack()
        else:
            if randint(1, 10) > 8:
                return HeavyAttack()
            
        return EnemyAttack()
    



class StageBehavior(Behavior):
    """Принимает список паттернов действий (классы CombatAction)"""
    def __init__(self, pattern: list):
        self.pattern = pattern
        self.index = 0

    def choose_action(self, actor, context):
        action_cls = self.pattern[self.index]
        action = action_cls()

        self.index += 1

        if self.index >= len(self.pattern):
            self.index = 0


        return action
    


def create_stage_behavior(pattern: list):
    return StageBehavior(pattern)
    



# фабрики AI-scored архетипов врагов
def create_smart_aggressive():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.7)
    attack.add(RandomVariationConsideration(), weight=0.9)
    behavior.add_action(attack)

    # ТЯЖЕЛАЯ АТАКА
    heavy = EnemyAction(HeavyAttack(), "Тяжёлая атака", base_score=0.7)
    heavy.add(HighHealthConsideration(), weight=2)
    behavior.add_action(heavy)

    # ЗАЩИТА
    defend = EnemyAction(Defend(), "Защита", base_score=0.4)
    defend.add(LowHealthConsideration(), weight=2.5)
    behavior.add_action(defend)

    return behavior



def create_poisonous_attacker():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.8)
    attack.add(RandomVariationConsideration(), weight=0.5)
    behavior.add_action(attack)

    # ТЯЖЕЛАЯ // СПЕЦИАЛЬНАЯ АТАКА
    special = EnemyAction(HeavyAttack(), "Спец. атака", base_score=0.9)
    special.add(HasPoisonEffectsConsideration(), weight=1)
    behavior.add_action(special)

    # ЗАЩИТА
    defend = EnemyAction(Defend(), "Защита", base_score=0.4)
    defend.add(LowHealthConsideration(), weight=1.5)
    defend.add(HasPoisonEffectsConsideration(), weight=2)
    behavior.add_action(defend)

    return behavior



def create_poisonous_defender():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.7)
    attack.add(RandomVariationConsideration(), weight=0.9)
    behavior.add_action(attack)


    # ЗАЩИТА
    defend = EnemyAction(Defend(), "Защита", base_score=0.4)
    defend.add(HasPoisonEffectsConsideration(), weight=2.5)
    behavior.add_action(defend)

    return behavior




def create_defender():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.6)
    attack.add(RandomVariationConsideration(), weight=0.8)
    attack.add(LowHealthConsideration(), weight=1.2)
    behavior.add_action(attack)

    # ТЯЖЕЛАЯ // СПЕЦИАЛЬНАЯ АТАКА
    special = EnemyAction(HeavyAttack(), "Спец. атака", base_score=0.4)
    special.add(LowHealthConsideration(), weight=2.5)
    behavior.add_action(special)

    # ЗАЩИТА
    defend = EnemyAction(Defend(), "Защита", base_score=0.8)
    defend.add(HighHealthConsideration(), weight=1.4)
    behavior.add_action(defend)

    return behavior




def create_effects_spammer():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.7)
    attack.add(PlayerLowArmorConsideration(), weight=1.8)
    attack.add(LowHealthConsideration(), weight=1.3)
    behavior.add_action(attack)

    # ПЛЕВОК ЯДОМ
    poison_strike = EnemyAction(PoisonStrike(), "Плевок ядом", base_score=1)
    poison_strike.add(NotHasPoisonEffectsConsideration(), weight=1)
    behavior.add_action(poison_strike)

    # ПЛЕВОК КИСЛОТОЙ
    acid_strike = EnemyAction(CorrosionStrike(), "Плевок кислотой", base_score=0.8)
    behavior.add_action(acid_strike)
    
    return behavior



def create_bleed_hunter():
    behavior = SmartBehavior()

    # ОБЫЧНАЯ АТАКА
    attack = EnemyAction(EnemyAttack(), "Атака", base_score=0.7)
    attack.add(RandomVariationConsideration(), weight=0.8)
    behavior.add_action(attack)

    # ВНЕЗАПНЫЙ УДАР (ПЕРВЫЙ ХОД)
    ambush = EnemyAction(AmbushAttack(), "Внезапная атака", base_score=0.5)
    ambush.add(FirstTurnConsideration(), weight=2)
    behavior.add_action(ambush)

    # ЗАЩИТА
    defend = EnemyAction(Defend(), "Защита", base_score=0.4)
    defend.add(LowHealthConsideration(), weight=2)
    defend.add(CountEffectConsideration("Кровотечение", base_count=3), weight=2.5)
    behavior.add_action(defend)
    
    return behavior