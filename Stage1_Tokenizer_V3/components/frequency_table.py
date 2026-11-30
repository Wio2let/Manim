from collections import Counter
from collections.abc import Iterable, Sequence

from manim import LEFT, RIGHT, Integer, SurroundingRectangle, Text, VGroup

Pair = tuple[str, str]


def count_pairs(corpus: Iterable[tuple[Sequence[str], int]]) -> Counter[Pair]:
    counts: Counter[Pair] = Counter()
    for sequence, frequency in corpus:
        for pair in zip(sequence, sequence[1:]):
            counts[pair] += frequency
    return counts


def merge_pair(sequence: Sequence[str], pair: Pair) -> tuple[str, ...]:
    result = []
    i = 0
    while i < len(sequence):
        if tuple(sequence[i:i + 2]) == pair:
            result.append("".join(pair))
            i += 2
        else:
            result.append(sequence[i])
            i += 1
    return tuple(result)


class FrequencyTable(VGroup):
    def __init__(self, pairs: Iterable[Pair], center_x: float):
        super().__init__()
        heading = Text("相邻对频率", font="Microsoft YaHei", font_size=24, color="#FFAE72")
        heading.move_to([center_x, 1.85, 0])
        self.add(heading)
        self.rows = {}
        self.values = {}
        for index, pair in enumerate(pairs):
            y = 1.34 - index * 0.46
            name = Text(f"({pair[0]}, {pair[1]})", font="Consolas", font_size=23)
            name.move_to([center_x - 1.10, y, 0], aligned_edge=LEFT)
            count = Integer(0, font_size=25)
            count.move_to([center_x + 1.14, y, 0], aligned_edge=RIGHT)
            row = VGroup(name, count)
            self.rows[pair] = row
            self.values[pair] = count
            self.add(row)

    def highlight(self, pair: Pair, color: str):
        return SurroundingRectangle(self.rows[pair], color=color, buff=0.12, stroke_width=2)
