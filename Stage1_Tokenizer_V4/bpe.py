import math
import sys
from collections import Counter
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, ChangeDecimalToValue, Dot, FadeIn, FadeOut, Indicate, Integer, Line,
    ReplacementTransform, Text, Transform, TransformFromCopy, VGroup, config, rate_functions,
)

# V3 只提供已有的算法和 Serena 音频播放入口。
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Stage1_Tokenizer_V3"))
from components.frequency_table import count_pairs, merge_pair
from main import Stage1V3BPE

BG = "#071526"
WHITE = "#F2F5FC"
TOKEN = "#FFAE72"
MATCH = "#FFD0A2"
SCAN = "#FFF4E2"
MUTED = "#B2BAB4"
YS = (1.25, 0.48, -0.29, -1.06)
CORPUS = [tuple("low") + ("</w>",)] * 3 + [tuple("lower") + ("</w>",)]


def text(value, size=27, color=WHITE, mono=False):
    return Text(value, font="Consolas" if mono else "Microsoft YaHei", font_size=size, color=color)


def note(value, x, y, color=MUTED, size=23):
    return text(value, size, color).move_to([x, y, 0], aligned_edge=LEFT)


def row(sequence, y, x=-5.7, step=0.64):
    result = VGroup()
    for symbol in sequence:
        glyph = text(symbol, 35, TOKEN, True)
        if result:
            prior = result[-1]
            x = prior.get_x() + max(step, (prior.width + glyph.width) / 2 + 0.19)
        result.add(glyph.move_to([x, y, 0]))
    return result


def spans(sequence, pair):
    """与 merge_pair 相同，命中后跳过两个符号。"""
    result = []
    i = 0
    while i < len(sequence):
        length = 2 if tuple(sequence[i:i + 2]) == pair else 1
        result.append((i, length))
        i += length
    return result


def bar(first, second, dy=0.28, color=MATCH):
    return Line(first.get_center() + DOWN * dy, second.get_center() + DOWN * dy,
                color=color, stroke_width=4)


def markers(rows, pair_index, dy=0.28):
    return VGroup(*[bar(line[pair_index], line[pair_index + 1], dy) for line in rows])


def stats(corpus):
    return count_pairs((sequence, 1) for sequence in corpus)


class Tally(VGroup):
    def __init__(self, counts, filled=False):
        super().__init__()
        self.add(note("相邻对频率", 1.65, 1.93, MATCH))
        self.numbers = {}
        self.labels = {}
        for i, (pair, count) in enumerate(counts.items()):
            y = 1.21 - 0.43 * i
            label = text(f"{pair[0]} · {pair[1]}", 25, WHITE, True).move_to([2.55, y, 0])
            value = Integer(count if filled else 0, font_size=27, color=MATCH).move_to([4.6, y, 0])
            self.numbers[pair] = value
            self.labels[pair] = label
            self.add(label, value)


class BPEV4(Stage1V3BPE):
    timeline_name = "timeline.json"

    def at(self, seconds, name=None):
        remaining = math.ceil((self.beat_start + seconds - self.time) * config.frame_rate - 1e-6)
        if remaining > 0:
            self.wait(remaining / config.frame_rate)
        if name:
            self.cues.append({"name": name, "time": self.time, "planned_offset": seconds})

    def scan(self, corpus, rows, table, step):
        seen = Counter()
        cursor = None
        for sequence, line in zip(corpus, rows):
            for i, pair in enumerate(zip(sequence, sequence[1:])):
                seen[pair] += 1
                source = line[i:i + 2].get_center()
                target = table.numbers[pair]
                follow = bar(line[i], line[i + 1], color=SCAN)
                pulse = Dot(source, radius=0.065, color=SCAN)
                self.add(pulse)
                self.play(FadeIn(follow) if cursor is None else Transform(cursor, follow),
                          Indicate(line[i], color=SCAN, scale_factor=1.12),
                          Indicate(line[i + 1], color=SCAN, scale_factor=1.12),
                          pulse.animate.move_to(target.get_center() + LEFT * 0.32), run_time=step * 0.56)
                plus = text("+1", 21, MATCH, True).next_to(target, RIGHT, buff=0.2)
                self.play(FadeOut(pulse), FadeIn(plus), ChangeDecimalToValue(target, seen[pair]),
                          run_time=step * 0.29)
                self.remove(plus)
                if cursor is None:
                    cursor = follow
        if cursor is not None:
            self.play(FadeOut(cursor), run_time=0.13)
        assert seen == stats(corpus)

    def fuse(self, corpus, old_rows, new_rows, pair, approach, contact, settle):
        together, joining, shifting = [], [], []
        flashes = VGroup()
        for sequence, old, new in zip(corpus, old_rows, new_rows):
            plan = spans(sequence, pair)
            assert len(plan) == len(new) == len(merge_pair(sequence, pair))
            for j, (i, length) in enumerate(plan):
                result = new[j]
                if length == 2:
                    joint = VGroup(old[i], old[i + 1])
                    midpoint = joint.get_center()
                    gap = (old[i].width + old[i + 1].width) / 4
                    together.extend((old[i].animate.move_to(midpoint + LEFT * gap),
                                     old[i + 1].animate.move_to(midpoint + RIGHT * gap)))
                    merged = result.copy().move_to(midpoint)
                    joining.append(ReplacementTransform(joint, merged))
                    shifting.append(ReplacementTransform(merged, result))
                    flashes.add(Dot(midpoint, radius=0.085, color=SCAN))
                else:
                    shifting.append(ReplacementTransform(old[i], result))
        if together:
            self.play(*together, run_time=approach, rate_func=rate_functions.ease_out_cubic)
            self.add(flashes)
            self.play(*joining, FadeOut(flashes, scale=2.0), run_time=contact)
        self.play(*shifting, run_time=settle)
        for old, new in zip(old_rows, new_rows):
            self.remove(old, *old, *new)
            self.add(new)


def chapter(scene):
    counts = stats(CORPUS)
    first = max(counts, key=counts.__getitem__)
    candidates = [pair for pair, count in counts.items() if count == counts[first]]
    changed = [merge_pair(sequence, first) for sequence in CORPUS]
    refreshed = stats(changed)
    second = max(refreshed, key=refreshed.__getitem__)
    final = [merge_pair(sequence, second) for sequence in changed]
    finished = stats(final)
    rows = [row(seq, y) for seq, y in zip(CORPUS, YS)]
    after_first = [row(seq, y) for seq, y in zip(changed, YS)]
    after_second = [row(seq, y) for seq, y in zip(final, YS)]
    title = note("字符怎样合并成子词？", -5.95, 3.14, WHITE, 43)
    subtitle = note("BPE  ·  字符级训练", -5.95, 2.49, MATCH)
    scene.add(title, subtitle)
    kinds = note("训练语料   low × 3   lower × 1", -5.95, 1.93)
    words = [row(("".join(seq[:-1]),), y) for seq, y in zip(CORPUS, YS)]
    total = Integer(0, font_size=26, color=WHITE).move_to([-3.6, -2.39, 0])
    total_caption = note("总符号数", -5.95, -2.39)
    pair_total = Integer(0, font_size=26, color=WHITE).move_to([1.48, -2.39, 0])
    pair_caption = note("相邻对出现总次数", -1.65, -2.39)
    rule1 = note(f"{first[0]} + {first[1]} → {''.join(first)}", -5.7, -3.1, MATCH, 27)
    rule2 = note(f"{second[0]} + {second[1]} → {''.join(second)}", -0.9, -3.1, MATCH, 27)
    with scene.beat("4_1"):
        scene.play(FadeIn(kinds), run_time=0.8)
        scene.at(4.93, "展开四行词形")
        for word in words:
            scene.play(FadeIn(word, shift=RIGHT * 0.25), run_time=0.47)
        scene.at(7.2, "逐字分离")
        for word, glyphs in zip(words, rows):
            scene.play(ReplacementTransform(word, VGroup(*glyphs[:-1])), run_time=0.7)
        scene.at(10.8, "逐行加词尾")
        for glyphs in rows:
            scene.play(FadeIn(glyphs[-1], shift=UP * 0.1), run_time=0.41)
            scene.remove(*glyphs)
            scene.add(glyphs)
        scene.at(13.4, "累计总符号数")
        scene.add(total_caption, total)
        scene.play(ChangeDecimalToValue(total, sum(map(len, CORPUS))), run_time=0.84)

    with scene.beat("4_2a"):
        scene.focus(-2.10, 0.43, 11.5, time=1.4)
        scene.at(3.27, "连接相邻的 l 和 o")
        legal = bar(rows[0][0], rows[0][1], color=SCAN)
        scene.play(FadeIn(legal), Indicate(rows[0][1], color=SCAN), run_time=0.82)
        scene.at(5.47, "隔着 o 的连接被阻断")
        a, b, c = [glyph.get_center() + DOWN * .35 for glyph in rows[0][:3]]
        blocked = VGroup(Line(a, b + LEFT*.16, color="#F48D8D", stroke_width=3),
                         Line(b + RIGHT*.16, c, color="#F48D8D", stroke_width=3),
                         Line(b + UP*.12, b + DOWN*.12, color="#F48D8D", stroke_width=3))
        scene.play(FadeOut(legal), FadeIn(blocked), Indicate(rows[0][1], color="#F48D8D"), run_time=0.78)
        scene.at(7.2, "扫描沿当前行到边界")
        edge = Line(rows[0][-1].get_right()+RIGHT*.22+UP*.23,
                    rows[0][-1].get_right()+RIGHT*.22+DOWN*.26, color=SCAN)
        dot = Dot(rows[0][0].get_center()+DOWN*.32, radius=.056, color=SCAN)
        scene.play(FadeOut(blocked), FadeIn(dot), FadeIn(edge), run_time=.4)
        scene.play(dot.animate.move_to(edge.get_center()+DOWN*.3), run_time=1.04)
        scene.play(FadeOut(dot), FadeOut(edge), run_time=.25)
        scene.widen(time=.63)

    table = Tally(counts)
    with scene.beat("4_2b"):
        scene.play(FadeIn(table, shift=LEFT*.18), run_time=1.14)
        scene.at(2.13, "逐对扫描与脉冲累计")
        scene.scan(CORPUS, rows, table, .43)
        scene.at(8.6, "公布第一轮相邻对总次数")
        scene.add(pair_caption, pair_total)
        scene.play(ChangeDecimalToValue(pair_total, sum(counts.values())), run_time=.86)

    first_marks, other_marks = markers(rows, 0), markers(rows, 1, .37)
    with scene.beat("4_3a"):
        scene.focus(-.44, .12, 12.7, time=1.05)
        scene.at(1.4, "逐行指出第一个并列候选")
        for mark in first_marks:
            scene.play(FadeIn(mark), run_time=.38)
        scene.at(3.4, "逐行指出第二个并列候选")
        for mark in other_marks:
            scene.play(FadeIn(mark), run_time=.38)
        for group in (first_marks, other_marks):
            scene.remove(*group)
            scene.add(group)
        scene.at(5.4, "同时突出两个候选频次")
        scene.play(*[Indicate(table.numbers[pair], color=SCAN) for pair in candidates], run_time=.9)
        scene.at(7.4, "展示两种合并结果")
        options = note("  /  ".join(f"{' + '.join(pair)} → {''.join(pair)}" for pair in candidates), -5.7, -3.15, MATCH)
        scene.play(FadeIn(options), run_time=.55)

    with scene.beat("4_3b"):
        cursor = Dot(rows[0][0].get_left()+LEFT*.35+DOWN*.45, color=SCAN, radius=.055)
        scene.play(FadeOut(options), FadeIn(cursor), run_time=.38)
        scene.play(cursor.animate.move_to(first_marks[0].get_start()+DOWN*.15), run_time=1.25)
        scene.at(2.2, "定位按行遍历的首个命中")
        scene.play(Indicate(first_marks[0], color=SCAN), run_time=1.15)
        scene.at(4.33, "锁定首遇的 l-o")
        scene.play(FadeOut(cursor), Indicate(table.labels[first], color=SCAN), run_time=.93)
        scene.at(5.8, "只保留胜出候选的四次命中")
        scene.play(FadeOut(other_marks), Indicate(first_marks, color=SCAN, scale_factor=1), run_time=1.1)

    with scene.beat("4_4"):
        scene.play(TransformFromCopy(table.labels[first], rule1), run_time=.85)
        scene.at(1.2, "准备融合四组 l-o")
        scene.play(Indicate(first_marks, color=SCAN, scale_factor=1), run_time=1.34)
        scene.at(3.3, "靠近、凝聚并补位")
        scene.remove(first_marks, *first_marks, table)
        scene.fuse(CORPUS, rows, after_first, first, 2.06, .96, 1.72)
        scene.at(8.2, "总符号数变化")
        scene.play(ChangeDecimalToValue(total, sum(map(len, changed))), FadeOut(pair_total),
                   FadeOut(pair_caption), run_time=1.8)
        scene.widen(time=.68)

    new_table = Tally(refreshed)
    with scene.beat("4_5"):
        lost = note("o 与 w 的旧相邻关系消失", 1.3, 1.93)
        scene.play(FadeIn(lost, shift=LEFT*.16), run_time=1.07)
        scene.at(2, "突出合并后的新邻接")
        new_marks = markers(after_first, 0)
        scene.play(FadeOut(lost), FadeIn(new_marks), run_time=1.15)
        scene.at(4.07, "新表随第一次数值更新出现")
        scene.add(new_table)
        scene.remove(new_marks, *new_marks)
        scene.scan(changed, after_first, new_table, .48)
        scene.at(9.3, "发布重扫频率与总数")
        scene.add(pair_caption, pair_total)
        scene.play(Indicate(new_table.numbers[second], color=SCAN),
                   ChangeDecimalToValue(pair_total, sum(refreshed.values())), run_time=1.49)

    with scene.beat("4_6"):
        scene.play(TransformFromCopy(new_table.labels[second], rule2), run_time=.91)
        scene.at(1.4, "高亮四组 lo-w")
        second_marks = markers(after_first, 0)
        scene.play(FadeIn(second_marks), run_time=1.18)
        scene.at(3.3, "第二轮接触、融合与补位")
        scene.remove(second_marks, *second_marks, new_table)
        scene.fuse(changed, after_first, after_second, second, 2.06, .96, 1.62)
        scene.at(8.1, "更新符号数和相邻对总数")
        scene.play(ChangeDecimalToValue(total, sum(map(len, final))),
                   ChangeDecimalToValue(pair_total, sum(finished.values())), run_time=1.6)
        scene.at(10, "显示最终频率表")
        final_table = Tally(finished, filled=True)
        scene.play(FadeIn(final_table, shift=LEFT*.2), run_time=1.05)

    unseen = (*"lowest", "</w>")
    intermediate = merge_pair(unseen, first)
    result = merge_pair(intermediate, second)
    raw = row(unseen, .65, -1.40, .53)
    work = row(unseen, -.70, .78, .63)
    partial = row(intermediate, -.70, .78, .63)
    done = row(result, -.70, .78, .63)
    with scene.beat("4_7a"):
        source_title = note("输入  lowest", -1.7, 1.35, MATCH)
        scene.play(FadeOut(kinds), FadeOut(final_table), FadeOut(total), FadeOut(total_caption), FadeOut(pair_total),
                   FadeOut(pair_caption), *[FadeOut(line) for line in after_second],
                   Transform(subtitle, note("推理  ·  按顺序复用训练规则", -5.95, 2.49, MATCH)),
                   rule1.animate.move_to([-3.65, .30, 0]), rule2.animate.move_to([-3.65, -.58, 0]),
                   run_time=1.56)
        scene.at(2.2, "引入未见输入 lowest")
        scene.play(FadeIn(source_title), FadeIn(raw), run_time=1.35)
        scene.at(4.8, "镜头内突出第一条规则")
        scene.focus(-.1, .24, 12.4, time=.83)
        scene.play(Indicate(rule1, color=SCAN), run_time=.53)
        scene.at(6.27, "应用第一条规则")
        scene.play(TransformFromCopy(raw, work), run_time=.51)
        scene.fuse([unseen], [work], [partial], first, .52, .32, .38)
        scene.play(Indicate(partial[0], color=SCAN), run_time=.66)

    with scene.beat("4_7b"):
        scene.play(Indicate(rule2, color=SCAN), run_time=1.18)
        scene.at(1.6, "应用第二条规则")
        scene.fuse([intermediate], [partial], [done], second, .78, .50, .67)
        scene.at(3.7, "检查剩余相邻对")
        assert all(pair not in (first, second) for pair in zip(result, result[1:]))
        for i in range(len(result)-1):
            check = bar(done[i], done[i+1], color=SCAN)
            scene.play(FadeIn(check), run_time=.29)
            scene.play(FadeOut(check), run_time=.25)
        scene.at(6.2, "停止条件")
        scene.play(FadeIn(note("没有可用规则，停止切分", .76, -1.47, MATCH)), run_time=.77)
        scene.at(8.4, "回到广角查看最终结果")
        scene.widen(time=1.48)


BPEV4.chapter = staticmethod(chapter)
