import unicodedata

from manim import (
    DOWN, LEFT, PI, RIGHT, UR, Arc, Arrow, Circle, Dot, FadeIn, FadeOut, GrowArrow, Indicate, Line,
    ReplacementTransform, SurroundingRectangle, Text, Transform, TransformFromCopy, VGroup,
)

from components.frequency_table import merge_pair
from components.token_box import COLORS, token_row as draw_token_row
from scenes.bpe_training import GREEN, GRAY, ORANGE, label

TOKENS = ("I", "␠like", "␠AI")
VOCAB = dict(zip(TOKENS, ("41", "208", "9")))
BLUE = COLORS["codepoint"]
VECTOR = ("0.12", "−0.30", "0.08", "0.42")


def spelling(symbol: str) -> str:
    return symbol.replace("␠", "‘ ’")


def token_row(items, y, x=-6.15, kind="token"):
    return draw_token_row(tuple(map(spelling, items)), y, x, kind)


def header(scene, title, topic):
    scene.add(label(title, 45, -6.15, 3.19), label(topic, 21, -6.15, 2.58, "#94A8C3"))


def track(caption, items, y, x=-6.15, kind="token"):
    return VGroup(label(caption, 21, x, y + 0.53, COLORS[kind]), token_row(tuple(items), y, x, kind))


def stack(scene, *objects, time=0.55):
    scene.play(*[FadeIn(obj, shift=UP_SHIFT) for obj in objects], run_time=time)


UP_SHIFT = -0.09 * DOWN


def opening(scene):
    header(scene, "一句话怎样进入模型？", "TOKENIZER · 从文本到向量")
    raw = track("输入", ("I like AI",), 1.12, kind="text")
    tokens = track("分词器切出的片段", TOKENS, -0.12)
    ids = VGroup(
        label("查教学词表", 21, -6.15, -0.84, COLORS["id"]),
        VGroup(*[label(f"{spelling(token)} → {VOCAB[token]}", 27, x, -1.37, COLORS["id"])
                 for token, x in zip(TOKENS, (-6.15, -3.98, -0.98))]),
    )
    vectors = track("嵌入矩阵取行", tuple(f"E[{i}]" for i in VOCAB.values()), -2.61, kind="vector")
    with scene.beat("1_1"):
        hero = Text("I like AI", font="Consolas", font_size=84, color=COLORS["text"])
        stack(scene, hero)
        scene.cue("推近第一个字符", 0.25)
        glyph_x, glyph_y, _ = hero[0].get_center()
        scene.focus(glyph_x, glyph_y + 0.38, 9.5, time=0.95)
        scene.play(Indicate(hero[0], color=BLUE, scale_factor=1.15), run_time=0.55)
        scene.play(ReplacementTransform(hero, raw[1]), FadeIn(raw[0]), run_time=0.68)
        scene.widen()
    with scene.beat("1_2a"):
        stack(scene, tokens, label("‘ ’ 标出前导空格", 23, 1.65, -0.12, GRAY))
    with scene.beat("1_2b"):
        scene.play(TransformFromCopy(tokens[1], ids[1]), FadeIn(ids[0]), run_time=0.75)
    with scene.beat("1_3"):
        scene.play(TransformFromCopy(ids[1], vectors[1]), FadeIn(vectors[0]), run_time=0.75)
        scene.play(TransformFromCopy(vectors[1][1], token_row(VECTOR, -2.61, -1.91, "vector")), run_time=0.72)


def smile():
    return VGroup(
        Circle(radius=0.27, color=ORANGE, stroke_width=2),
        Dot([-0.085, 0.06, 0], radius=0.025, color=ORANGE),
        Dot([0.085, 0.06, 0], radius=0.025, color=ORANGE),
        Arc(radius=0.12, start_angle=PI, angle=PI, color=ORANGE, stroke_width=2),
    )


def utf8(scene):
    header(scene, "Unicode 码点怎样变成字节？", "UTF-8 · Unicode Transformation Format · 8-bit")
    examples = (
        ("2_1", "A", (7,), ("0",)),
        ("2_2", "中", (4, 6, 6), ("1110", "10", "10")),
        ("2_3", "😀", (3, 6, 6, 6), ("11110", "10", "10", "10")),
    )
    previous = None
    for key, character, widths, prefixes in examples:
        bits = f"{ord(character):0{sum(widths)}b}"
        chunks = tuple(bits[sum(widths[:i]):sum(widths[:i + 1])] for i in range(len(widths)))
        templates = tuple(prefix + "x" * width for prefix, width in zip(prefixes, widths))
        values = tuple(prefix + chunk for prefix, chunk in zip(prefixes, chunks))
        encoded = tuple(f"{byte:02X}" for byte in character.encode("utf-8"))
        assert encoded == tuple(f"{int(value, 2):02X}" for value in values)
        glyph = smile().move_to([-5.86, 1.49, 0]) if key == "2_3" else label(character, 35, -6.15, 1.49)
        code = label(f"U+{ord(character):04X}", 31, -5.32, 1.49, BLUE)
        payload = track("码点载荷", chunks, 0.46, kind="codepoint")
        frame = track("字节模板", templates, -0.66, kind="byte")
        filled = token_row(values, -0.66, kind="byte")
        result = track(f"十六进制  ·  {len(encoded)} 字节", encoded, -1.82, kind="byte")
        with scene.beat(key):
            changes = [FadeIn(obj) for obj in (glyph, code)]
            if previous is not None:
                changes.extend(FadeOut(obj) for obj in previous)
            scene.play(*changes, run_time=0.52)
            scene.cue("拆分载荷", 0.32)
            scene.focus(-1.50, 0.36, 10.45)
            stack(scene, payload, frame)
            scene.cue("填入前缀并计算字节", 0.58)
            self_bits = VGroup(*[item.copy() for item in payload[1]])
            scene.add(self_bits)
            scene.play(FadeOut(frame[1]), ReplacementTransform(self_bits, filled), run_time=0.68)
            scene.play(TransformFromCopy(filled, result[1]), FadeIn(result[0]), run_time=0.65)
            scene.widen()
            if key == "2_3":
                stack(scene, label("A：1 字节     中：3 字节     笑脸：4 字节", 27, -6.15, -2.93, GREEN))
        previous = (glyph, code, payload, frame[0], filled, result)


def apply_steps(scene, sequence, pairs, y, x, show_rules=False):
    row = token_row(sequence, y, x)
    stack(scene, row)
    rule = None
    for pair in pairs:
        index = next(i for i, candidate in enumerate(zip(sequence, sequence[1:])) if candidate == pair)
        selected = SurroundingRectangle(VGroup(row[index], row[index + 1]), color=GREEN, buff=0.035)
        if show_rules:
            text = f"{spelling(pair[0])} + {spelling(pair[1])} → {spelling(''.join(pair))}"
            next_rule = label(text, 24, -6.15, -1.69, ORANGE)
            scene.play(FadeIn(selected), FadeIn(next_rule) if rule is None else ReplacementTransform(rule, next_rule),
                       run_time=0.34)
            rule = next_rule
            scene.wait(0.48)
        else:
            scene.play(FadeIn(selected), run_time=0.30)
        sequence = merge_pair(sequence, pair)
        next_row = token_row(sequence, y, x)
        merged = VGroup(row[index], row[index + 1])
        remaining = [*row[:index], *row[index + 2:]]
        targets = [*next_row[:index], *next_row[index + 1:]]
        center = next_row[index].get_center()
        scene.play(FadeOut(selected), row[index].animate.move_to(center + LEFT * 0.12),
                   row[index + 1].animate.move_to(center + RIGHT * 0.12), run_time=0.38)
        scene.play(
            ReplacementTransform(merged, next_row[index]),
            *[ReplacementTransform(source, target) for source, target in zip(remaining, targets)],
            run_time=0.4,
        )
        scene.remove(row, *row, *next_row)
        scene.add(next_row)
        row = next_row
    if rule is not None:
        scene.play(FadeOut(rule), run_time=0.24)
    return row, sequence


def pipeline(scene):
    header(scene, "一句话如何经过分词器？", "教学分词器 · 规范化 / 预切分 / 子词合并 / 词表")
    first_char = label("Ｉ", 43, -6.15, 1.19)
    rest = label("like AI", 43, -5.37, 1.19)
    normalize_note = label("全角 I", 21, -6.15, 1.77, BLUE)
    normalized = unicodedata.normalize("NFKC", "Ｉ like AI")
    ranges = track("预切分范围", TOKENS, 0.16)
    rules = label("应用教学用合并规则", 21, -6.15, -0.47, ORANGE)
    with scene.beat("3_1"):
        stack(scene, first_char, rest, normalize_note)
        scene.cue("全角 I 规范化", 0.51)
        scene.focus(-2.50, 1.02, 10.75)
        scene.play(Transform(first_char, label(normalized[0], 43, -6.15, 1.19)),
                   ReplacementTransform(normalize_note, label("NFKC → 普通大写 I", 21, -6.15, 1.77, BLUE)),
                   run_time=0.9)
        scene.widen()
    with scene.beat("3_2"):
        scene.play(TransformFromCopy(VGroup(first_char, rest), ranges[1]), FadeIn(ranges[0]), run_time=0.7)
    with scene.beat("3_3a"):
        stack(scene, rules)
        _, first = apply_steps(
            scene, tuple("␠like"), (("l", "i"), ("li", "k"), ("lik", "e"), ("␠", "like")),
            -1.00, -4.4, show_rules=True,
        )
    with scene.beat("3_3b"):
        stack(scene, token_row(("I",), -1.00), time=0.3)
        _, second = apply_steps(scene, tuple("␠AI"), (("␠", "A"), ("␠A", "I")), -1.00, 0.25, show_rules=True)
    with scene.beat("3_4"):
        result = ("I", *first, *second)
        stack(scene, track("查词表得到 Token ID", tuple(VOCAB[token] for token in result), -2.43, kind="id"))
    with scene.beat("3_5"):
        stack(scene, label("子词算法举例     BPE   /   Unigram", 27, -6.15, -3.29, BLUE))


def byte_bpe(scene):
    header(scene, "三个字节一定是一个 Token 吗？", "BYTE-LEVEL BPE · 先映射，再按已学规则合并")
    source = track("“中”的 UTF-8 字节", tuple(f"{b:02X}" for b in "中".encode("utf-8")), 1.36, kind="byte")
    symbols = ("b1", "b2", "b3")
    mapped = track("一一映射 · 教学基础符号", symbols, 0.25)
    with scene.beat("5_1"):
        stack(scene, source)
        scene.cue("三个字节一一映射", 0.35)
        stack(scene, mapped[0])
        for byte, symbol in zip(source[1], mapped[1]):
            scene.play(TransformFromCopy(byte, symbol), run_time=0.34)
    pair = ("b1", "b2")
    with scene.beat("5_2"):
        stack(scene, label("规则表甲 · b1 + b2 → b1b2", 22, -6.15, -0.48, ORANGE))
        left_row, left = apply_steps(scene, symbols, (pair,), -1.16, -6.15)
        scene.cue("无匹配规则，停止", 0.58)
        stack(scene, label(f"停止 · {len(left)} 个 Token", 25, -6.15, -1.87, GREEN))
    with scene.beat("5_3"):
        stack(scene, label("规则表乙 · 再加 b1b2 + b3 → b1b2b3", 22, 0.13, -0.48, ORANGE))
        right_row, right = apply_steps(scene, symbols, (pair, ("b1b2", "b3")), -1.16, 0.13)
        scene.cue("两条规则完成", 0.66)
        stack(scene, label(f"停止 · {len(right)} 个 Token", 25, 0.13, -1.87, GREEN))
    with scene.beat("5_4"):
        restored = tuple(f"{b:02X}" for b in "中".encode("utf-8"))
        scene.play(TransformFromCopy(left_row, token_row(restored, -2.51, -6.15, "byte")),
                   TransformFromCopy(right_row, token_row(restored, -2.51, 0.13, "byte")), run_time=0.75)
        stack(scene, label("还原字节完全相同", 23, -6.15, -3.26, BLUE))


def embedding(scene):
    header(scene, "Token ID 怎样取出一个向量？", "VOCABULARY 词表 · EMBEDDING 嵌入")
    spelling = token_row(("␠like",), 0.72, -6.15)
    number = token_row((VOCAB["␠like"],), 0.72, -3.88, "id")
    idx = ("207", "208", "209")
    values = (("0.01", "0.26", "−0.08", "0.09"), VECTOR, ("0.43", "0.11", "0.06", "−0.21"))
    matrix = VGroup()
    for i, (index, row) in enumerate(zip(idx, values)):
        y = 0.70 - i * 0.62
        matrix.add(VGroup(label(index, 23, 0.25, y, COLORS["id"]), token_row(row, y, 1.29, "vector")))
    grid = VGroup(*[
        Line([1.23, 1.00 - i * 0.62, 0], [6.05, 1.00 - i * 0.62, 0],
             color="#284652", stroke_width=1.5) for i in range(4)
    ])
    with scene.beat("6_1"):
        stack(scene, label("教学词表查询", 22, -6.15, 1.47, ORANGE), spelling)
        scene.play(TransformFromCopy(spelling, number), run_time=0.65)
    with scene.beat("6_2"):
        base = label("E ∈ ℝ", 26, 0.25, 1.48, ORANGE)
        exponent = label("V × D", 17, 0, 0, ORANGE).next_to(base, UR, buff=0.02)
        note = label("· 局部三行", 22, 0, 0, GRAY).next_to(exponent, RIGHT, buff=0.22)
        note.set_y(base.get_y())
        stack(scene, VGroup(base, exponent, note), grid, matrix)
        scene.cue("定位 208 行", 0.47)
        selected = SurroundingRectangle(matrix[1], color=GREEN, buff=0.06)
        link = Arrow(number.get_right(), selected.get_left(), buff=0.12, stroke_width=2.5, color=GREEN)
        scene.play(Indicate(number), GrowArrow(link), FadeIn(selected), run_time=0.64)
        scene.focus(0.94, 0.28, 11.45)
    with scene.beat("6_3"):
        scene.widen()
        vector = token_row(VECTOR, -2.31, -6.15, "vector")
        direction = Arrow([-0.05, -2.31, 0], [2.56, -1.96, 0], color=COLORS["vector"], stroke_width=2.5)
        scene.play(TransformFromCopy(matrix[1][1], vector),
                   FadeIn(label("展开第 208 行 · 示意 D = 4", 25, -6.15, -1.66, GREEN)), run_time=0.82)
        scene.play(GrowArrow(direction), run_time=0.5)
    with scene.beat("6_4"):
        stack(scene, label("向量数值由训练学习", 23, -6.15, -3.20, COLORS["vector"]))
        scene.cue("衔接位置处理", 0.51)
        stack(scene, label("下一阶段 · 位置信息与注意力（RoPE）", 23, -0.55, -3.20, BLUE))


def special(scene):
    header(scene, "消息的边界和角色字段怎样区分？", "特殊 Token · 教学消息协议")
    close = label("[SEP]", 34, 4.95, 0.15, ORANGE)
    start = label("[CLS]", 34, -6.15, 0.15, ORANGE)
    with scene.beat("7_1"):
        stack(scene, start, close)
        stack(scene, label("分类位置 · 序列开头", 22, -6.15, 0.90, ORANGE),
              label("分隔 / 末尾", 22, 4.95, 0.90, ORANGE))
    with scene.beat("7_2"):
        stack(scene, label("role=user", 28, -3.75, 0.15, BLUE),
              label("普通头部文本", 22, -3.75, -0.64, BLUE))
        scene.cue("换行分开头部和正文", 0.38)
        stack(scene, label(r"\n", 28, -0.59, 0.15, GREEN), label("换行分界", 22, -0.59, -0.64, GREEN),
              label("你好！", 28, 1.98, 0.15), label("正文", 22, 1.98, -0.64, GRAY))
        stack(scene, label("借用 BERT 边界标记 · 中间字段为教学示意", 24, -6.15, -2.39, GRAY))
