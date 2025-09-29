import random
from .cards import Card

class AIAgent:
    def __init__(self, difficulty: str):
        self.diff = difficulty or 'normal'

    def choose_index(self, hand: list[Card], top_strength: int | None) -> int | None:
        # very simple heuristic: play the lowest card that beats top_strength; if none, pass
        candidates = sorted([(i, c) for i, c in enumerate(hand)], key=lambda x: x[1].strength())
        if top_strength is None:
            # start: pick low (beginner) or mid (hard+)
            if self.diff in ['legend','ghost','elite','hard']:
                return candidates[min(len(candidates)//2, len(candidates)-1)][0]
            return candidates[0][0]
        for i, c in candidates:
            if c.strength() > top_strength:
                # higher diff tries to conserve very high cards
                if self.diff in ['legend','ghost'] and c.strength() > 10 and random.random() < 0.5:
                    continue
                return i
        return None