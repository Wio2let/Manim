from manim import *
import os
from pathlib import Path

# Optional voiceover support. Silent rendering still works without this package.
try:
    from manim_voiceover import VoiceoverScene as _BaseScene
    HAS_VOICEOVER = True
except ImportError:
    _BaseScene = Scene
    HAS_VOICEOVER = False

# DeepSeek learning series — Stage 1: Tokenizer
# Manim Community Edition 0.19.x
# Silent:   manim -pql stage1_tokenizer.py Stage1Tokenizer
# Narrated: set STAGE1_VOICEOVER=1 and render the same scene.
#
# All token IDs and toy corpora are pedagogical examples, not DeepSeek's
# actual tokenizer vocabulary or implementation.

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 30
config.background_color = "#111313"

# Windows defaults. Change these to installed fonts if needed.
FONT = "Microsoft YaHei"
MONO = "Consolas"

BG = "#111313"
PANEL = "#202424"
PANEL_2 = "#292E2C"
WHITE = "#F3F0E9"
MUTED = "#B2BAB4"
CYAN = "#FFAE72"
BLUE = "#93B9EB"
GREEN = "#A6D6A4"
YELLOW = "#FFD380"
PINK = "#F8A7A1"
PURPLE = "#CCAEE8"
DIVIDER = "#3B4641"


def label(text, size=28, color=WHITE, font=FONT, **kwargs):
    """Create text using a known font; fit_text() handles safe sizing."""
    return Text(text, font=font, font_size=size, color=color, **kwargs)


def fit_text(mob, max_width, max_height=None):
    """
    Shrink text only when it exceeds its allocated area.
    Crucially, never scale a narrow glyph UP to fill a token box.
    This prevents single characters such as 'l', 'I' and '.' becoming huge.
    """
    factor = 1.0
    if mob.width > max_width:
        factor = min(factor, max_width / mob.width)
    if max_height is not None and mob.height > max_height:
        factor = min(factor, max_height / mob.height)
    if factor < 1.0:
        mob.scale(factor)
    return mob


def card(title, body=None, width=3.2, height=1.5, accent=CYAN):
    rect = RoundedRectangle(
        corner_radius=0.08,
        width=width,
        height=height,
        stroke_color=DIVIDER,
        stroke_width=1.6,
        fill_color=PANEL,
        fill_opacity=1,
    )
    title_obj = fit_text(
        label(title, 27, accent),
        max_width=width - 0.30,
        max_height=0.43,
    )
    title_obj.move_to(rect.get_top() + DOWN * 0.37)
    marker = Line(rect.get_corner(UL) + RIGHT * 0.14 + DOWN * 0.10,
                  rect.get_corner(UL) + RIGHT * 0.42 + DOWN * 0.10,
                  color=accent, stroke_width=3)
    group = VGroup(rect, marker, title_obj)

    if body:
        body_obj = fit_text(
            label(body, 21, WHITE),
            max_width=width - 0.30,
            max_height=0.42,
        )
        body_obj.move_to(rect.get_center() + DOWN * 0.18)
        group.add(body_obj)
    return group


def token_boxes(
    tokens,
    y,
    x_center=0,
    box_w=0.82,
    color=CYAN,
    font_size=25,
    box_height=0.68,
    max_box_w=1.95,
):
    """
    Draw token chips. Width grows with token length, while text is only
    downscaled to fit. Short glyphs remain at their intended font size.
    """
    gap = 0.10
    widths = [
        max(box_w, min(max_box_w, 0.52 + 0.115 * len(tok)))
        for tok in tokens
    ]
    total = sum(widths) + gap * (len(tokens) - 1)
    x = x_center - total / 2
    group = VGroup()

    for tok, w in zip(tokens, widths):
        rect = RoundedRectangle(
            corner_radius=0.10,
            width=w,
            height=box_height,
            stroke_color=color,
            stroke_width=1.6,
            fill_color=PANEL_2,
            fill_opacity=1,
        )
        font = MONO if tok.isascii() else FONT
        tx = fit_text(
            label(tok, font_size, WHITE, font=font),
            max_width=w - 0.18,
            max_height=box_height - 0.14,
        )
        tx.move_to(rect.get_center())
        item = VGroup(rect, tx).move_to([x + w / 2, y, 0])
        group.add(item)
        x += w + gap
    return group


class Stage1Tokenizer(_BaseScene):
    def construct(self):
        self.camera.background_color = BG
        top = Line([-6.55, 3.46, 0], [6.55, 3.46, 0], color=DIVIDER, stroke_width=1.5)
        bottom = Line([-6.55, -3.83, 0], [6.55, -3.83, 0], color=DIVIDER, stroke_width=1.5)
        tab = label("tokenizer.py", 14, MUTED, font=MONO)
        tab.move_to([-6.45, 3.70, 0], aligned_edge=LEFT)
        self.chrome = VGroup(top, bottom, tab)
        self.outgoing = []
        self.add(self.chrome)
        narrated = os.getenv("STAGE1_VOICEOVER", "0").strip() == "1"

        if narrated:
            if not HAS_VOICEOVER:
                raise RuntimeError(
                    "Voiceover mode requested, but manim-voiceover is not installed "
                    "in this Python environment. Run: uv sync"
                )
            from local_voiceover import LocalVoiceover
            project = Path(__file__).resolve().parent.parent
            root = Path(os.getenv("STAGE1_TTS_ROOT", str(project / ".local" / "qwen3-tts")))
            voice = os.getenv("STAGE1_TTS_VOICE", "Serena")
            self.set_speech_service(LocalVoiceover(root, voice), create_subcaption=False)
            self.construct_with_voiceover()
        else:
            self.construct_silent()

    def construct_silent(self):
        self.opening()
        self.unicode_utf8()
        self.tokenizer_pipeline()
        self.bpe_training()
        self.byte_level_bpe()
        self.vocabulary_embedding()
        self.special_tokens()
        self.recap()

    def construct_with_voiceover(self):
        # Voiceover blocks are section-level synchronization points.
        # Each block waits if its narration is longer than the animation.
        with self.voiceover(text=(
            "欢迎来到第一阶段，Tokenizer，分词器。"
            "这一阶段我们会沿着一条完整链路，理解文本怎样经过编码和切分，"
            "变成 Token ID，最后通过 Embedding 查表得到向量。"
            "先记住，Tokenizer 和 Embedding 是两个不同的组件。"
        )):
            self.opening()

        with self.voiceover(text=(
            "首先区分字形、Unicode 码点和字节。"
            "屏幕上看到的是字形，Unicode 给字符分配码点，"
            "UTF 八再把码点编码成一个或多个字节。"
            "例如大写字母 A 在 UTF 八中占一个字节，汉字中通常占三个字节，"
            "这个笑脸表情对应的码点占四个字节。"
            "字节数量并不等于 Token 数量。"
        )):
            self.unicode_utf8()

        with self.voiceover(text=(
            "一个常见的 Tokenizer 流程，可能包括规范化、预分词、"
            "子词算法以及词表查找。具体模型不一定包含完全相同的步骤。"
            "这里用 SP 加单词表示一个教学用的空格标记。"
            "它只是为了让我们看清空格可能属于 Token 的可见表示，"
            "不是所有模型都使用这种写法。"
        )):
            self.tokenizer_pipeline()

        with self.voiceover(text=(
            "现在看 B P E，也就是字节对编码。"
            "训练时，先把语料拆成基础符号，统计相邻符号对的频率，"
            "选择最高频的一对合并成新符号，再重新统计。"
            "本例中，low 出现三次，lower 出现一次。"
            "l 和 o，以及 o 和 w 的频率并列为四次。"
            "为了演示，我们先选择 l 和 o 合并成 lo。"
            "重新统计后，lo 和 w 出现四次，于是合并成 low。"
            "训练得到的合并规则会保存在 Tokenizer 中。"
            "推理时不会临时重新训练词表，而是应用已经学到的规则。"
        )):
            self.bpe_training()

        with self.voiceover(text=(
            "Byte-level B P E 从字节符号出发，而不是要求每个 Unicode 字符"
            "都必须直接成为一个 Token。"
            "例如汉字中经过 UTF 八编码得到三个字节，"
            "Tokenizer 可以把这些字节映射为基础符号，"
            "再根据训练得到的规则合并高频字节序列。"
            "所以 Token 不等于字符，也不等于字节。"
        )):
            self.byte_level_bpe()

        with self.voiceover(text=(
            "切分完成后，Tokenizer 会根据词表把每个 Token 映射为整数 ID。"
            "这个 ID 本质上是词表中的索引，不是语义向量。"
            "模型随后使用 Token ID 查询 Embedding 矩阵，"
            "取出对应的一行 D 维向量，作为后续神经网络的输入。"
        )):
            self.vocabulary_embedding()

        with self.voiceover(text=(
            "特殊 Token 用来表达消息边界、角色或控制信息。"
            "它们不是普通文本里随意出现的字符串，"
            "而是 Tokenizer 和模型协议共同定义的结构标记。"
            "这里使用抽象占位符讲解结构，不代表某一个模型的实际 Token 拼写。"
        )):
            self.special_tokens()

        with self.voiceover(text=(
            "最后回顾整条链路。文本经过字符编码和 Tokenizer，"
            "得到 Token ID；Embedding 再把 ID 转成向量。"
            "请牢牢记住：字节不等于 Token，Token 不等于 Token ID，"
            "Token ID 也不等于 Embedding。"
            "下一讲，我们会亲手统计 B P E 的相邻符号对频率，"
            "一步一步训练出一个小词表。"
        )):
            self.recap()

    def hold_for_transition(self):
        # 旁白补时期间保留章节末帧，进入下一章时再移除。
        self.outgoing = [mob for mob in self.mobjects if mob is not self.chrome]

    def enter_chapter(self, *incoming):
        self.play(
            *[FadeOut(mob) for mob in self.outgoing],
            *[FadeIn(mob, shift=UP * 0.10) for mob in incoming],
            run_time=0.6,
        )
        self.outgoing = []

    def heading(self, kicker, title, subtitle=None):
        k = fit_text(label(kicker.upper(), 18, CYAN, font=MONO), 12.4, 0.34)
        k.move_to([-6.30, 3.06, 0], aligned_edge=LEFT)

        t = fit_text(label(title, 42, WHITE), 12.4, 0.70)
        t.next_to(k, DOWN, buff=0.13, aligned_edge=LEFT)

        items = [k, t]
        if subtitle:
            s = fit_text(label(subtitle, 22, MUTED), 12.4, 0.42)
            s.next_to(t, DOWN, buff=0.10, aligned_edge=LEFT)
            items.append(s)

        self.enter_chapter(*items)
        return VGroup(*items)

    def opening(self):
        kicker = fit_text(label("DEEPSEEK LEARNING SERIES  /  STAGE 01", 21, CYAN), 12.4, 0.38)
        title = fit_text(label("Tokenizer：文字如何变成模型输入？", 47, WHITE), 12.6, 0.82)
        sub = fit_text(label("从 Unicode、UTF-8，到 BPE、Token ID 与 Embedding", 25, MUTED), 12.4, 0.46)

        kicker.to_edge(UP, buff=1.05)
        title.move_to(ORIGIN + UP * 0.65)
        sub.next_to(title, DOWN, buff=0.25)

        self.add(title)
        self.play(FadeIn(kicker), FadeIn(sub), run_time=0.8)
        self.wait(0.5)

        names = [
            ("原始文本", "我喜欢 AI", CYAN),
            ("Tokenizer", "切分与编码", BLUE),
            ("Token IDs", "[41, 208, 9]", GREEN),
            ("Embedding", "向量表示", PURPLE),
        ]
        cards = VGroup()
        xs = [-5.1, -1.7, 1.7, 5.1]
        for (name, body, col), x in zip(names, xs):
            c = card(name, body, width=2.65, height=1.55, accent=col)
            c.move_to([x, -1.25, 0])
            cards.add(c)

        arrows = VGroup(*[
            Arrow(cards[i].get_right(), cards[i + 1].get_left(),
                  buff=0.12, color=MUTED, stroke_width=3,
                  max_tip_length_to_length_ratio=0.18)
            for i in range(3)
        ])
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.18) for c in cards], lag_ratio=0.15))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2))

        note = fit_text(
            label("Tokenizer 把文本变成 Token ID；Embedding 再把 ID 映射为向量。", 23, YELLOW),
            12.3, 0.42
        ).to_edge(DOWN, buff=0.48)
        self.play(FadeIn(note))
        self.wait(1.4)
        self.hold_for_transition()

    def unicode_utf8(self):
        self.heading(
            "01  /  TEXT ENCODING",
            "字符、码点、字节：不是同一个概念",
            "先从计算机如何表示文字开始"
        )

        cols = [
            ("A", "U+0041", ["41"], BLUE),
            ("中", "U+4E2D", ["E4", "B8", "AD"], CYAN),
            ("笑脸", "U+1F600", ["F0", "9F", "98", "80"], PINK),
        ]
        x_positions = [-4.4, 0, 4.4]
        top_labels = VGroup(
            label("显示出来的字形", 20, MUTED),
            label("Unicode 码点", 20, MUTED),
            label("UTF-8 字节（十六进制）", 20, MUTED),
        )
        for obj, x in zip(top_labels, x_positions):
            fit_text(obj, 3.7, 0.35).move_to([x, 1.42, 0])

        groups = VGroup()
        for (ch, cp, bs, col), x in zip(cols, x_positions):
            circle = Circle(
                radius=0.43,
                stroke_color=col,
                stroke_width=3,
                fill_color=PANEL_2,
                fill_opacity=1,
            ).move_to([x, 0.55, 0])
            if ch == "笑脸":
                char_obj = VGroup(
                    Dot([-0.11, 0.08, 0], radius=0.035, color=WHITE),
                    Dot([0.11, 0.08, 0], radius=0.035, color=WHITE),
                    Arc(radius=0.14, start_angle=PI, angle=PI, color=WHITE, stroke_width=3),
                ).move_to(circle)
            else:
                char_obj = fit_text(label(ch, 32, WHITE), 0.70, 0.58).move_to(circle)
            cp_obj = fit_text(label(cp, 22, col, font=MONO), 2.8, 0.38)
            cp_obj.move_to([x, -0.25, 0])
            arrow = Arrow(cp_obj.get_bottom(), [x, -0.78, 0], color=MUTED, buff=0.06)

            byte_group = VGroup()
            gap = 0.10
            w = 0.78
            total_w = len(bs) * w + (len(bs) - 1) * gap
            start_x = x - total_w / 2
            for j, b in enumerate(bs):
                r = RoundedRectangle(
                    width=w, height=0.52, corner_radius=0.08,
                    stroke_color=col, fill_color=PANEL, fill_opacity=1
                )
                tx = fit_text(label(b, 18, WHITE, font=MONO), w - 0.12, 0.34).move_to(r)
                byte_group.add(VGroup(r, tx).move_to([start_x + w / 2 + j * (w + gap), -1.28, 0]))

            groups.add(VGroup(circle, char_obj, cp_obj, arrow, byte_group))

        self.play(FadeIn(top_labels), LaggedStart(*[FadeIn(g) for g in groups], lag_ratio=0.18))
        conclusion = fit_text(
            label("UTF-8 字节数：A = 1；中 = 3；笑脸 = 4", 25, YELLOW),
            12.3, 0.42
        ).to_edge(DOWN, buff=0.48)
        self.play(FadeIn(conclusion))
        self.wait(1.8)
        self.hold_for_transition()

    def tokenizer_pipeline(self):
        self.heading(
            "02  /  TOKENIZER PIPELINE",
            "Tokenizer 内部通常有哪些步骤？",
            "不同模型实现不同；下面是常见的概念流程"
        )
        steps = [
            ("Normalization", "可选规范化", BLUE),
            ("Pre-tokenization", "粗粒度切分", CYAN),
            ("BPE / Unigram", "子词切分", GREEN),
            ("Vocabulary", "查表得到 ID", YELLOW),
        ]
        boxes = VGroup()
        for i, (title, desc, col) in enumerate(steps):
            b = card(title, desc, width=2.75, height=1.42, accent=col)
            b.move_to([-4.8 + i * 3.2, 1.05, 0])
            boxes.add(b)

        arrows = VGroup(*[
            Arrow(boxes[i].get_right(), boxes[i + 1].get_left(),
                  buff=0.10, color=MUTED, stroke_width=2.5)
            for i in range(3)
        ])
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.12) for b in boxes], lag_ratio=0.15))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15))

        inp = fit_text(
            label("输入：  I love artificial intelligence.", 27, WHITE, font=MONO),
            11.8, 0.48
        ).move_to([0, -0.05, 0])
        self.play(Write(inp))

        # Use an explicit ASCII teaching marker instead of Ġ, which is absent
        # from some Windows fonts and was rendered as missing-glyph squares.
        out = token_boxes(
            ["I", "SP+love", "SP+artificial", "SP+intelligence", "."],
            -1.35, x_center=0, box_w=0.82, color=GREEN, font_size=20,
            max_box_w=2.05
        )
        self.play(FadeIn(out, shift=UP * 0.12))

        note = fit_text(
            label("SP+ 是本动画的教学标记，表示该 Token 前面带有空格；并非通用 Token 拼写。", 20, MUTED),
            12.3, 0.42
        ).to_edge(DOWN, buff=0.46)
        self.play(FadeIn(note))
        self.wait(1.6)
        self.hold_for_transition()

    def bpe_training(self):
        self.heading(
            "03  /  BPE TRAINING",
            "BPE：统计相邻符号对，再逐轮合并",
            "用一个极小语料，观察合并规则如何产生"
        )

        corpus_title = label("训练语料", 23, CYAN).move_to([-5.0, 1.48, 0])
        row1_label = label("low × 3", 23, WHITE).move_to([-5.0, 0.58, 0])
        row2_label = label("lower × 1", 23, WHITE).move_to([-5.0, -0.28, 0])

        row1 = token_boxes(["l", "o", "w", "</w>"], 0.58,
                           x_center=0.15, box_w=0.72, color=BLUE, font_size=23)
        row2 = token_boxes(["l", "o", "w", "e", "r", "</w>"], -0.28,
                           x_center=0.15, box_w=0.72, color=BLUE, font_size=23)
        self.play(FadeIn(corpus_title), FadeIn(row1_label), FadeIn(row2_label),
                  FadeIn(row1), FadeIn(row2))

        counts = fit_text(
            label("相邻对频率： (l,o)=4   (o,w)=4   (w,</w>)=3   其他=1", 22, YELLOW),
            12.2, 0.42
        ).move_to([0, -1.18, 0])
        tie = fit_text(
            label("最高频出现并列；本例为了演示，先选择 l + o。", 20, MUTED),
            12.2, 0.38
        ).move_to([0, -1.70, 0])
        self.play(Write(counts), FadeIn(tie))
        self.play(
            Indicate(row1[0], color=YELLOW), Indicate(row1[1], color=YELLOW),
            Indicate(row2[0], color=YELLOW), Indicate(row2[1], color=YELLOW)
        )

        rule1 = fit_text(label("合并规则 1：  l + o  →  lo", 28, GREEN), 12.2, 0.48)
        rule1.to_edge(DOWN, buff=0.42)
        self.play(Write(rule1))
        self.wait(0.8)

        self.play(FadeOut(row1), FadeOut(row2), FadeOut(counts), FadeOut(tie), FadeOut(rule1))
        row1b = token_boxes(["lo", "w", "</w>"], 0.58,
                            x_center=0.15, box_w=0.82, color=GREEN, font_size=23)
        row2b = token_boxes(["lo", "w", "e", "r", "</w>"], -0.28,
                            x_center=0.15, box_w=0.82, color=GREEN, font_size=23)
        self.play(FadeIn(row1b), FadeIn(row2b))

        counts2 = fit_text(
            label("重新统计： (lo,w)=4   (w,</w>)=3   其他=1", 22, YELLOW),
            12.2, 0.42
        ).move_to([0, -1.18, 0])
        self.play(Write(counts2))
        self.play(
            Indicate(row1b[0], color=YELLOW), Indicate(row1b[1], color=YELLOW),
            Indicate(row2b[0], color=YELLOW), Indicate(row2b[1], color=YELLOW)
        )

        rule2 = fit_text(label("合并规则 2：  lo + w  →  low", 28, GREEN), 12.2, 0.48)
        rule2.to_edge(DOWN, buff=0.42)
        self.play(Write(rule2))
        self.wait(0.8)

        self.play(FadeOut(row1b), FadeOut(row2b), FadeOut(counts2), FadeOut(rule2))
        final1 = token_boxes(["low", "</w>"], 0.58,
                             x_center=0.15, box_w=1.02, color=GREEN, font_size=23)
        final2 = token_boxes(["low", "e", "r", "</w>"], -0.28,
                             x_center=0.15, box_w=0.82, color=GREEN, font_size=23)
        self.play(FadeIn(final1), FadeIn(final2))
        result = fit_text(label("词表逐渐加入新片段：  lo  →  low", 26, YELLOW), 12.2, 0.46)
        result.to_edge(DOWN, buff=0.45)
        self.play(Write(result))
        self.wait(1.0)

        self.play(FadeOut(final1), FadeOut(final2), FadeOut(result),
                  FadeOut(row1_label), FadeOut(row2_label), FadeOut(corpus_title))

        unseen = label("遇到训练中没出现过的新词： lowest", 29, WHITE)
        unseen.move_to([0, 1.30, 0])
        chars = token_boxes(["l", "o", "w", "e", "s", "t", "</w>"], 0.28,
                            x_center=0, box_w=0.68, color=BLUE, font_size=21)
        self.play(Write(unseen), FadeIn(chars))

        stage1 = token_boxes(["lo", "w", "e", "s", "t", "</w>"], 0.28,
                             x_center=0, box_w=0.78, color=GREEN, font_size=21)
        self.play(FadeOut(chars), FadeIn(stage1))
        self.wait(0.45)

        stage2 = token_boxes(["low", "e", "s", "t", "</w>"], 0.28,
                             x_center=0, box_w=0.90, color=YELLOW, font_size=21)
        self.play(FadeOut(stage1), FadeIn(stage2))
        explain = fit_text(
            label("推理时应用已学到的合并规则，不会临时重新训练词表。", 22, MUTED),
            12.2, 0.42
        ).to_edge(DOWN, buff=0.48)
        self.play(FadeIn(explain))
        self.wait(1.6)
        self.hold_for_transition()

    def byte_level_bpe(self):
        self.heading(
            "04  /  BYTE-LEVEL BPE",
            "Byte-level BPE：从字节符号开始",
            "先编码为字节，再把字节映射成基础符号"
        )
        char = label("中", 54, WHITE).move_to([-4.8, 0.72, 0])
        arrow1 = Arrow(char.get_right(), [-3.2, 0.72, 0], color=MUTED, buff=0.15)

        bytes_group = token_boxes(["E4", "B8", "AD"], 0.72,
                                  x_center=-1.55, box_w=0.82, color=BLUE, font_size=22)
        arrow2 = Arrow(bytes_group.get_right(), [1.0, 0.72, 0], color=MUTED, buff=0.15)
        mapped = token_boxes(["b1", "b2", "b3"], 0.72,
                             x_center=2.55, box_w=0.82, color=CYAN, font_size=22)

        self.play(FadeIn(char), GrowArrow(arrow1), FadeIn(bytes_group),
                  GrowArrow(arrow2), FadeIn(mapped))

        note1 = label("Unicode U+4E2D", 21, MUTED).next_to(char, DOWN, buff=0.30)
        note2 = label("UTF-8：E4 B8 AD", 21, MUTED).next_to(bytes_group, DOWN, buff=0.30)
        note3 = label("基础字节符号", 21, MUTED).next_to(mapped, DOWN, buff=0.30)
        self.play(FadeIn(note1), FadeIn(note2), FadeIn(note3))
        self.wait(0.7)

        merge1 = token_boxes(["b1b2", "b3"], -0.78,
                             x_center=2.55, box_w=1.08, color=GREEN, font_size=22)
        merge2 = token_boxes(["b1b2b3"], -1.65,
                             x_center=2.55, box_w=1.45, color=YELLOW, font_size=22)

        self.play(Indicate(mapped[0], color=YELLOW), Indicate(mapped[1], color=YELLOW))
        # Fade/replace groups instead of Transforming groups with different
        # child counts, which can leave oversized ghost glyphs behind.
        self.play(FadeOut(mapped), FadeIn(merge1))
        self.play(FadeOut(merge1), FadeIn(merge2))

        takeaway = fit_text(
            label("高频字节序列可以合并成更长的 Token；Token 不等于 Unicode 字符。", 22, YELLOW),
            12.2, 0.42
        ).to_edge(DOWN, buff=0.40)
        self.play(FadeIn(takeaway))
        self.wait(1.6)
        self.hold_for_transition()

    def vocabulary_embedding(self):
        self.heading(
            "05  /  VOCABULARY & ID",
            "Vocabulary：Token 如何变成整数 ID？",
            "ID 是词表中的索引，不是这个词的语义向量"
        )
        headers = VGroup(
            label("Token", 23, CYAN).move_to([-3.6, 1.42, 0]),
            label("Token ID", 23, CYAN).move_to([-0.9, 1.42, 0]),
            label("说明", 23, CYAN).move_to([3.2, 1.42, 0]),
        )
        rows = [
            ("low", "317", "词片段示例"),
            ("est", "902", "词片段示例"),
            ("中", "1456", "教学用 Token"),
            (".", "13", "标点 Token"),
        ]
        row_groups = VGroup()
        for i, (tok, idx, desc) in enumerate(rows):
            y = 0.78 - i * 0.58
            line = Line([-5.3, y - 0.26, 0], [5.3, y - 0.26, 0],
                        color=DIVIDER, stroke_width=1)
            token_font = MONO if tok.isascii() else FONT
            vals = VGroup(
                label(tok, 24, WHITE, font=token_font).move_to([-3.6, y, 0]),
                label(idx, 24, YELLOW, font=MONO).move_to([-0.9, y, 0]),
                fit_text(label(desc, 21, MUTED), 2.6, 0.35).move_to([3.2, y, 0]),
                line,
            )
            row_groups.add(vals)

        self.play(FadeIn(headers), LaggedStart(*[FadeIn(r) for r in row_groups], lag_ratio=0.12))
        self.wait(0.8)

        lookup = label("Token ID = 317", 27, GREEN).move_to([-3.2, -1.85, 0])
        arrow = Arrow(lookup.get_right(), [0.0, -1.85, 0], color=GREEN, buff=0.12)
        matrix = label("E ∈ ℝ", 34, WHITE)
        exponent = label("V×D", 19, WHITE).next_to(matrix, UR, buff=0.03)
        matrix = VGroup(matrix, exponent)
        matrix.move_to([2.3, -1.80, 0])
        self.play(Write(lookup), GrowArrow(arrow), Write(matrix))

        row_highlight = SurroundingRectangle(row_groups[0][0:2], color=YELLOW, buff=0.08)
        self.play(Create(row_highlight))
        caption = fit_text(
            label("用 ID=317 查询 Embedding 矩阵第 317 行，得到 D 维向量。", 21, MUTED),
            12.2, 0.42
        ).to_edge(DOWN, buff=0.38)
        self.play(FadeIn(caption))
        self.wait(1.6)
        self.hold_for_transition()

    def special_tokens(self):
        self.heading(
            "06  /  SPECIAL TOKENS",
            "特殊 Token：不仅承载内容，也承载结构",
            "使用抽象消息格式示意；不是某个模型的真实 Token 拼写"
        )
        prompt = VGroup(
            label("[MSG_START]", 23, YELLOW, font=MONO),
            label("[ROLE=user]", 23, CYAN, font=MONO),
            label("你好！", 24, WHITE),
            label("[MSG_END]", 23, YELLOW, font=MONO),
        ).arrange(RIGHT, buff=0.14).move_to([0, 1.05, 0])
        frame = SurroundingRectangle(prompt, color=YELLOW, buff=0.22, corner_radius=0.12)
        self.play(FadeIn(prompt), Create(frame))
        self.play(Indicate(prompt[0], color=YELLOW), Indicate(prompt[3], color=YELLOW))

        annotations = VGroup(
            label("消息开始标记", 20, YELLOW).move_to([-4.1, -0.05, 0]),
            label("角色字段", 20, CYAN).move_to([-1.35, -0.05, 0]),
            label("普通文本内容", 20, WHITE).move_to([1.30, -0.05, 0]),
            label("消息结束标记", 20, YELLOW).move_to([4.25, -0.05, 0]),
        )
        self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.1) for a in annotations], lag_ratio=0.12))

        arrows = VGroup(
            Arrow(annotations[0].get_top(), prompt[0].get_bottom(), color=YELLOW, buff=0.08),
            Arrow(annotations[1].get_top(), prompt[1].get_bottom(), color=CYAN, buff=0.08),
            Arrow(annotations[2].get_top(), prompt[2].get_bottom(), color=WHITE, buff=0.08),
            Arrow(annotations[3].get_top(), prompt[3].get_bottom(), color=YELLOW, buff=0.08),
        )
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1))

        note = fit_text(
            label("特殊 Token 表达结构或控制信息；消息正文仍由 Tokenizer 编码。", 21, MUTED),
            12.2, 0.42
        ).to_edge(DOWN, buff=0.42)
        self.play(FadeIn(note))
        self.wait(1.7)
        self.hold_for_transition()

    def recap(self):
        title = fit_text(label("阶段 1：完整链路回顾", 42, WHITE), 12.2, 0.72)
        title.to_edge(UP, buff=0.62)
        self.enter_chapter(title)

        chain = [
            ("文本", "Text", CYAN),
            ("Unicode", "码点", BLUE),
            ("UTF-8", "字节", PURPLE),
            ("Tokenizer", "切分 / 合并", GREEN),
            ("Vocabulary", "Token ID", YELLOW),
            ("Embedding", "向量", PINK),
        ]
        cards = VGroup()
        for i, (a, b, col) in enumerate(chain):
            c = card(a, b, width=1.85, height=1.35, accent=col)
            c.move_to([-5.55 + i * 2.22, 0.42, 0])
            cards.add(c)

        arrows = VGroup(*[
            Arrow(cards[i].get_right(), cards[i + 1].get_left(),
                  color=MUTED, buff=0.08, stroke_width=2.5,
                  max_tip_length_to_length_ratio=0.18)
            for i in range(len(cards) - 1)
        ])
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in cards], lag_ratio=0.12))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.12))

        key = fit_text(
            label("字节 ≠ Token；Token ≠ Token ID；Token ID ≠ Embedding。", 26, YELLOW),
            12.2, 0.48
        ).move_to([0, -1.12, 0])
        self.play(Write(key))

        next_text = fit_text(
            label("下一讲：手算 BPE 相邻对频率，逐轮训练出一个小词表。", 22, MUTED),
            12.2, 0.42
        ).to_edge(DOWN, buff=0.52)
        self.play(FadeIn(next_text))
        self.wait(2.2)
