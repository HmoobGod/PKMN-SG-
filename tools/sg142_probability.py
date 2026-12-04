"""Read-only host-side probability arithmetic for supplied modeled damage rolls.

Native stage odds are from battle_util.c GetCriticalHitOdds, NOT a live
critical-stage or accuracy resolver. The caller must supply the validated
native-effective accuracy and separate normal/critical damage distributions.
No game state, RNG, target choice, or PP is accessed. Pair convolution assumes
both actions execute and their rolls are independent; it is not a full-turn
survival forecast when the first hit can cancel or change the second action.
"""
from collections import Counter
from fractions import Fraction


def critical_probability(generation, stage, *, blocked=False, forced=False):
    if generation < 2 or not 0 <= stage <= 4:
        raise ValueError('unsupported generation or critical stage')
    if blocked:
        return Fraction(0)
    if forced:
        return Fraction(1)
    if generation == 2:
        return Fraction((17, 32, 64, 85, 128)[stage], 256)
    odds = ((24, 8, 2, 1, 1) if generation >= 7 else
            (16, 8, 2, 1, 1) if generation == 6 else (16, 8, 4, 3, 2))
    return Fraction(1, odds[stage])


def hit_distribution(normal, critical, accuracy, crit_chance):
    """Combine a miss and 16 equally likely rolls in each hit branch."""
    normal, critical = tuple(normal), tuple(critical)
    if len(normal) != 16 or len(critical) != 16:
        raise ValueError('each damage branch must contain exactly 16 rolls')
    if any(type(x) is not int or x < 0 for x in normal + critical):
        raise ValueError('damage rolls must be nonnegative integers')
    accuracy, crit_chance = Fraction(accuracy), Fraction(crit_chance)
    if not (0 <= accuracy <= 1 and 0 <= crit_chance <= 1):
        raise ValueError('probabilities must be in [0,1]')
    result = Counter({0: 1 - accuracy})
    for branch, weight in ((normal, accuracy * (1 - crit_chance)),
                           (critical, accuracy * crit_chance)):
        for roll in branch:
            result[roll] += weight / 16
    return {damage: mass for damage, mass in sorted(result.items()) if mass}


def independent_pair(first, second):
    """Damage sum only: both actions execute on the same unchanged target."""
    if sum(first.values()) != 1 or sum(second.values()) != 1:
        raise ValueError('each input distribution must have unit mass')
    result = Counter()
    for a, pa in first.items():
        for b, pb in second.items():
            result[a + b] += pa * pb
    return dict(sorted(result.items()))


def knockout_probability(distribution, hp):
    if type(hp) is not int or hp <= 0:
        raise ValueError('target HP must be positive')
    return sum((p for damage, p in distribution.items() if damage >= hp), Fraction(0))
