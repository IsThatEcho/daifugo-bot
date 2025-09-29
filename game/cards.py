import os
import random
from dataclasses import dataclass
from PIL import Image

SUITS = ['S', 'H', 'D', 'C']  # Spade, Heart, Diamond, Club
RANKS = ['3','4','5','6','7','8','9','10','J','Q','K','A','2']  # Daifugō order (3 low, 2 high)
JOKER_COUNT = 2

@dataclass(frozen=True)
class Card:
    suit: str | None  # None for Joker
    rank: str | None  # None for Joker

    @property
    def key(self):
        return 'JOKER' if self.suit is None else f'{self.suit}{self.rank}'

    def strength(self) -> int:
        if self.suit is None:
            return 100
        return RANKS.index(self.rank)

class Deck:
    def __init__(self):
        self.cards: list[Card] = [Card(s, r) for s in SUITS for r in RANKS] + [Card(None, None) for _ in range(JOKER_COUNT)]
        random.shuffle(self.cards)

    def deal(self, n_players: int) -> list[list[Card]]:
        hands = [[] for _ in range(n_players)]
        for i, c in enumerate(self.cards):
            hands[i % n_players].append(c)
        return hands

class Renderer:
    def __init__(self, assets_dir: str):
        self.assets_dir = assets_dir

    def path_for(self, card: Card) -> str:
        if card.suit is None:
            return os.path.join(self.assets_dir, 'JOKER.jpg')
        # Example naming: S3.jpg, H10.jpg, DA.jpg, C2.jpg
        return os.path.join(self.assets_dir, f'{card.suit}{card.rank}.jpg')