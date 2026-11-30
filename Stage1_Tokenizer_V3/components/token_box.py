from manim import RoundedRectangle, Text, VGroup

BACKGROUND = "#071526"
COLORS = {
    "text": "#F2F5FC",
    "codepoint": "#7EB6FF",
    "byte": "#61DCE5",
    "token": "#FFAE72",
    "id": "#C2A5FF",
    "vector": "#85E5A8",
}


def token_row(symbols: tuple[str, ...], y: float, x: float = -6.15, kind: str = "token") -> VGroup:
    cells = VGroup()
    color = COLORS[kind]
    for symbol in symbols:
        width = max(0.66, 0.36 + 0.16 * len(symbol))
        anchor = [x + width / 2, y, 0]
        text = Text(symbol, font="Consolas", font_size=28, color=color).move_to(anchor)
        if kind == "byte":
            frame = RoundedRectangle(
                width=width, height=0.56, corner_radius=0.06,
                fill_color=color, fill_opacity=0.09, stroke_color=color, stroke_width=1.3,
            ).move_to(anchor)
            cells.add(VGroup(frame, text))
        else:
            cells.add(VGroup(text))
        x += width + 0.13
    return cells
