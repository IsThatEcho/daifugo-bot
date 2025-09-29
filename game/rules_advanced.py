from dataclasses import dataclass
from typing import List, Optional
from .cards import Card, RANKS

@dataclass
class FullRulesOptions:
    yagiri: bool = True
    eight_cut: bool = True
    stairs: bool = True
    kakumei: bool = True
    suit_lock: bool = True
    burn: bool = True
    turn_seconds: int = 20
    total_minutes: int = 0  # 0なら無効

    def __str__(self):
        return (f'yagiri={self.yagiri}, 8cut={self.eight_cut}, stairs={self.stairs}, '
                f'kakumei={self.kakumei}, suit_lock={self.suit_lock}, burn={self.burn}, '
                f'turn={self.turn_seconds}s, total={self.total_minutes}m')

class Judge:
    """複数枚/階段/革命/縛り/焼き などの判定ロジックの土台。
    ここでは骨組みとインタフェースのみ（最小核に段階導入する想定）。
    """
    def __init__(self, opts: FullRulesOptions):
        self.opts = opts
        self.reversed = False  # 革命状態
        self.lock_suit: Optional[str] = None

    def validate_play(self, table_state, hand: List[Card], submit: List[int]) -> tuple[bool, str]:
        # submit: hand内のインデックス配列（0基準）
        # 1) 同枚数/同ランク or 階段かどうか
        # 2) 場の強さ比較（革命時は大小逆転）
        # 3) 縛り: lock_suit 中は同スートのみ
        # 4) Joker混在の扱い（代替/最強）
        # 5) 8切り/矢切/焼きの発火判定
        # 実装は段階的に拡張。今は型とエラーメッセージの雛形のみ。
        if not submit:
            return False, 'No cards selected.'
        # TODO: 実装
        return True, 'OK'

    def on_committed(self, played_cards: List[Card]):
        # 役に応じてフラグ更新（革命／縛り／場流し 等）
        pass
