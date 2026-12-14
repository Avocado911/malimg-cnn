#!/usr/bin/env python3
# Dibuja assets/journey.svg: el F1 macro en val de cada experimento (tabla de la seccion 3 del notebook)
# SVG a mano para que se vea igual en GitHub sin depender de matplotlib
from pathlib import Path

# (experimento, F1 macro val, etiqueta corta)
EXPERIMENTS = [
    (0, 0.0193, "baseline"), (1, 0.9159, "dense"), (2, 0.8844, "starter CNN"),
    (3, 0.9412, "rescaling"), (4, 0.9001, "lr 1e-4"), (5, 0.9236, "early stop"),
    (6, 0.8890, "lr 1e-3"), (7, 0.9738, "patience 10"), (8, 0.9036, "4th block"),
    (9, 0.9504, "batchnorm"), (10, 0.9597, "dropout .5"), (11, 0.9725, "dense 256"),
    (12, 0.9692, "dropout .7"), (13, 0.7195, "GAP"), (14, 0.9619, "1 channel"),
    (15, 0.9734, "class weight"), (16, 0.9390, "reduce LR"), (17, 0.9525, "padding"),
    (18, 0.9561, "384 px"), (19, 0.9552, "MobileNetV2"),
]
CHOSEN, TEST_F1 = 11, 0.9917

W, H = 900, 400
LEFT, RIGHT, TOP, BOTTOM = 60, 30, 60, 90
BG, GRID, FG, DIM = "#0e0b16", "#2a2238", "#e6e1f0", "#8a80a3"
PURPLE, GREEN, RED = "#c084fc", "#a3e635", "#f87171"
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"


def build():
    plot_w, plot_h = W - LEFT - RIGHT, H - TOP - BOTTOM
    step = plot_w / len(EXPERIMENTS)
    bar_w = step * 0.62

    def y_of(v):
        return TOP + plot_h * (1 - v)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="{FONT}" role="img" aria-label="Validation macro F1 of each of the 20 experiments">',
           f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
           f'<text x="{LEFT}" y="32" font-size="16" fill="{FG}" font-weight="bold">20 experiments, one change each</text>',
           f'<text x="{W - RIGHT}" y="32" font-size="12" fill="{DIM}" text-anchor="end">macro F1 on validation</text>']

    for v in (0, 0.25, 0.5, 0.75, 1.0):
        y = y_of(v)
        out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>')
        out.append(f'<text x="{LEFT - 8}" y="{y + 4:.1f}" font-size="11" fill="{DIM}" text-anchor="end">{v:.2f}</text>')

    # linea del resultado en test del modelo elegido
    ty = y_of(TEST_F1)
    out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{ty:.1f}" y2="{ty:.1f}" stroke="{GREEN}" stroke-dasharray="5 4"/>')
    out.append(f'<text x="{LEFT + 6}" y="{ty - 7:.1f}" font-size="12" fill="{GREEN}">test, Exp. 11: {TEST_F1}</text>')

    for i, (exp, f1, label) in enumerate(EXPERIMENTS):
        x = LEFT + i * step + (step - bar_w) / 2
        color = GREEN if exp == CHOSEN else RED if f1 < 0.8 else PURPLE
        opacity = "1" if exp == CHOSEN else "0.85"
        out.append(f'<rect x="{x:.1f}" y="{y_of(f1):.1f}" width="{bar_w:.1f}" height="{plot_h * f1:.1f}" '
                   f'rx="2" fill="{color}" opacity="{opacity}"><title>Exp. {exp} · {label}: {f1}</title></rect>')
        cx = x + bar_w / 2
        out.append(f'<text x="{cx:.1f}" y="{H - BOTTOM + 16}" font-size="11" fill="{FG}" text-anchor="middle">{exp}</text>')
        out.append(f'<text transform="translate({cx + 3:.1f} {H - BOTTOM + 26}) rotate(-40)" font-size="10" '
                   f'fill="{DIM}" text-anchor="end">{label}</text>')

    out.append("</svg>\n")
    return "".join(out)


if __name__ == "__main__":
    path = Path(__file__).resolve().parent.parent / "assets" / "journey.svg"
    path.parent.mkdir(exist_ok=True)
    path.write_text(build(), encoding="utf-8")
    print(path)
