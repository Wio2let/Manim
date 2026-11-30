from collections import Counter

from manim import (
    LEFT, RIGHT, FadeIn, FadeOut, Indicate, Line, ReplacementTransform,
    SurroundingRectangle, Text, TransformFromCopy, VGroup,
)

from components.frequency_table import FrequencyTable, count_pairs, merge_pair
from components.token_box import COLORS, token_row

ORANGE = "#FFAE72"
GREEN = COLORS["vector"]
GRAY = "#B2BAB4"
ROWS_Y = (1.27, 0.48, -0.31, -1.10)


def label(text: str, size: int, x: float, y: float, color: str = "#F3F0E9") -> Text:
    return Text(text, font="Microsoft YaHei", font_size=size, color=color).move_to(
        [x, y, 0], aligned_edge=LEFT,
    )


def totals(corpus, include_pairs: bool = True):
    symbols = sum(map(len, corpus))
    text = f"总符号数  {symbols}"
    if include_pairs:
        pairs = count_pairs((sequence, 1) for sequence in corpus)
        text += f"     相邻对出现总次数  {sum(pairs.values())}"
    return label(text, 25, -6.15, -2.40, GRAY)


def outline(*cells, color=ORANGE):
    return SurroundingRectangle(VGroup(*cells), color=color, buff=0.035, stroke_width=2.5)


def scan(scene, corpus, rows, table) -> None:
    seen = Counter()
    cursor = None
    for sequence, row in zip(corpus, rows):
        for i, pair in enumerate(zip(sequence, sequence[1:])):
            x1, y, _ = row[i].get_center()
            x2 = row[i + 1].get_x()
            box = Line([x1, y - 0.32, 0], [x2, y - 0.32, 0], color=ORANGE, stroke_width=4)
            seen[pair] += 1
            switch = FadeIn(box) if cursor is None else ReplacementTransform(cursor, box)
            scene.play(switch, Indicate(row[i], color="#FFDBA8", scale_factor=1.12),
                       Indicate(row[i + 1], color="#FFDBA8", scale_factor=1.12),
                       table.values[pair].animate.set_value(seen[pair]), run_time=0.43)
            cursor = box
    if cursor is not None:
        scene.play(FadeOut(cursor), run_time=0.18)
    assert seen == count_pairs((sequence, 1) for sequence in corpus)


def animate_prefix_merge(scene, old_rows, new_rows, *overlays) -> None:
    # 本示例两条规则的命中都在行首。统计与推理使用通用合并函数。
    approaching = [FadeOut(overlay) for overlay in overlays]
    merging = []
    for old, new in zip(old_rows, new_rows):
        pair = VGroup(old[0], old[1])
        center = new[0].get_center()
        approaching.extend((old[0].animate.move_to(center + LEFT * 0.14),
                            old[1].animate.move_to(center + RIGHT * 0.14)))
        merging.append(ReplacementTransform(pair, new[0]))
        merging.extend(ReplacementTransform(a, b) for a, b in zip(old[2:], new[1:]))
    scene.play(*approaching, run_time=0.66)
    scene.play(*merging, run_time=0.55)
    for old, new in zip(old_rows, new_rows):
        scene.remove(old, *old, *new)
        scene.add(new)


def play_bpe_training(scene) -> None:
    title = label("字符怎样合并成子词？", 46, -6.15, 3.19)
    subtitle = label("BPE · Byte Pair Encoding · 字节对编码", 21, -6.15, 2.58, ORANGE)
    scene.add(title, subtitle)
    corpus = [tuple("low") + ("</w>",)] * 3 + [tuple("lower") + ("</w>",)]
    rows = [token_row(sequence, y) for sequence, y in zip(corpus, ROWS_Y)]
    counts = count_pairs((sequence, 1) for sequence in corpus)
    table = FrequencyTable(counts, 4.50)
    source_label = label("训练语料  ·  low × 3   lower × 1", 24, -6.15, 1.85, ORANGE)
    metrics = totals(corpus, include_pairs=False)

    with scene.beat("4_1"):
        scene.play(FadeIn(source_label), run_time=0.4)
        scene.cue("展示四行语料", 0.34)
        for row in rows:
            scene.play(FadeIn(row), run_time=0.38)
        scene.play(FadeIn(metrics), run_time=0.32)

    with scene.beat("4_2a"):
        adjacent = outline(rows[0][0], rows[0][1], color=GREEN)
        scene.cue("圈住 l 和 o", 0.32)
        scene.play(FadeIn(adjacent), run_time=0.4)
        scene.cue("跳过 l 和 w", 0.54)
        skipped = label("l 与 w 中间隔着 o，跳过", 24, -6.15, -1.78, ORANGE)
        scene.play(FadeOut(adjacent), Indicate(rows[0][0]), Indicate(rows[0][2]),
                   FadeIn(skipped), run_time=0.55)

    with scene.beat("4_2b"):
        scene.play(FadeOut(skipped), FadeIn(table), run_time=0.34)
        scene.cue("扫描初始语料", 0.19)
        scan(scene, corpus, rows, table)
        new_metrics = totals(corpus)
        scene.play(ReplacementTransform(metrics, new_metrics), run_time=0.33)
        metrics = new_metrics

    # Counter 保留首次见到各对的顺序，max 在频率并列时返回首个命中。
    first = max(counts, key=counts.__getitem__)
    tied = [pair for pair, count in counts.items() if count == counts[first]]
    with scene.beat("4_3a"):
        tie_boxes = [table.highlight(pair, ORANGE) for pair in tied]
        scene.play(*[FadeIn(box) for box in tie_boxes], run_time=0.42)
    with scene.beat("4_3b"):
        scene.cue("锁定四组 l 和 o", 0.55)
        hits = [outline(row[0], row[1], color=GREEN) for row in rows]
        keep = table.highlight(first, GREEN)
        scene.play(*[FadeOut(box) for box in tie_boxes], FadeIn(keep),
                   *[FadeIn(box) for box in hits],
                   *[cell.animate.set_opacity(0.35) for row in rows for cell in row[2:]], run_time=0.48)

    changed = [merge_pair(sequence, first) for sequence in corpus]
    changed_rows = [token_row(sequence, y) for sequence, y in zip(changed, ROWS_Y)]
    rule1 = label(f"规则 1   {first[0]} + {first[1]} → {''.join(first)}", 26, -6.15, -3.12, GREEN)
    with scene.beat("4_4"):
        animate_prefix_merge(scene, rows, changed_rows, keep, table, *hits)
        next_metrics = totals(changed, include_pairs=False)
        scene.play(FadeIn(rule1), ReplacementTransform(metrics, next_metrics), run_time=0.45)
        metrics = next_metrics

    changed_counts = count_pairs((sequence, 1) for sequence in changed)
    second = max(changed_counts, key=changed_counts.__getitem__)
    second_table = FrequencyTable(changed_counts, 4.50)
    with scene.beat("4_5"):
        prior_neighbor = label("旧邻接 (o, w) 已消失", 21, -6.15, -1.78, ORANGE)
        scanning = label("正在重新扫描", 23, 3.18, 2.54, COLORS["byte"])
        scene.play(FadeIn(prior_neighbor), FadeIn(second_table), FadeIn(scanning), run_time=0.36)
        scene.cue("扫描合并后的语料", 0.34)
        scan(scene, changed, changed_rows, second_table)
        new_metrics = totals(changed)
        selected = second_table.highlight(second, GREEN)
        scene.play(ReplacementTransform(metrics, new_metrics), FadeOut(prior_neighbor), FadeOut(scanning),
                   FadeIn(selected), run_time=0.38)
        metrics = new_metrics

    final = [merge_pair(sequence, second) for sequence in changed]
    final_rows = [token_row(sequence, y) for sequence, y in zip(final, ROWS_Y)]
    final_counts = count_pairs((sequence, 1) for sequence in final)
    final_table = FrequencyTable(final_counts, 4.50)
    for pair, count in final_counts.items():
        final_table.values[pair].set_value(count)
    rule2 = label(f"规则 2   {second[0]} + {second[1]} → {''.join(second)}", 26, 0.48, -3.12, GREEN)
    with scene.beat("4_6"):
        animate_prefix_merge(scene, changed_rows, final_rows, second_table, selected)
        final_metrics = totals(final)
        scene.play(FadeIn(rule2), FadeIn(final_table),
                   ReplacementTransform(metrics, final_metrics), run_time=0.48)
        metrics = final_metrics

    unseen = tuple("lowest") + ("</w>",)
    after_first = merge_pair(unseen, first)
    after_second = merge_pair(after_first, second)
    original_display = token_row(unseen, 0.88)
    first_display = token_row(after_first, 0.01)
    second_display = token_row(after_second, -0.86)
    inference = label("推理  ·  lowest  ·  依次复用规则", 26, -6.15, 1.85, ORANGE)
    with scene.beat("4_7a"):
        scene.play(FadeOut(source_label), FadeOut(final_table),
                   *[FadeOut(row) for row in final_rows], FadeOut(metrics),
                   FadeIn(inference), FadeIn(original_display), run_time=0.5)
        scene.cue("应用第一条规则", 0.62)
        scene.focus(-1.85, -0.35, 10.65)
        scene.play(Indicate(rule1), TransformFromCopy(original_display, first_display), run_time=0.65)

    with scene.beat("4_7b"):
        scene.play(Indicate(rule2), TransformFromCopy(first_display, second_display), run_time=0.7)
        scene.play(FadeIn(label("没有匹配规则，停止切分", 24, -6.15, -1.72, GREEN)), run_time=0.38)
        scene.widen()
