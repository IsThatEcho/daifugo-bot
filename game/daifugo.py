from dataclasses import dataclass

@dataclass
class DaifugoRuleset:
    yagiri: bool = True      # 矢切
    eight_cut: bool = True   # 8切り
    seq_allowed: bool = True # 階段

    @classmethod
    def from_keywords(cls, text: str):
        t = text.lower()
        return cls(
            yagiri=('yagiri' in t or '矢切' in t) or ('yagiri' not in t and '矢切' not in t),
            eight_cut=('8' in t or 'eight' in t or '8-cut' in t or '8切' in t) or (t.strip()==''),
            seq_allowed=('seq' in t or 'stairs' in t or '階段' in t) or (t.strip()==''),
        )
