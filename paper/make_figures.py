"""Draw Figure 1 (macro and per-task success) for the English and French drafts."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT = Path(__file__).resolve().parent
W, H = 2000, 940
BASE = "#7F8F9B"
SADL = "#2F6F8F"
INK = "#1B1F24"
GRID = "#D9DEE3"
FONT = r"C:\Windows\Fonts\arial.ttf"
FONTB = r"C:\Windows\Fonts\arialbd.ttf"

MACRO = {
    "INTACT": {"baseline": 92.50, "sadl": 93.33},
    "LeWM": {"baseline": 54.17, "sadl": 72.22},
}
TASKS = ["PushT", "Cube", "Reacher", "TwoRoom"]
TASK = {
    "INTACT": {"baseline": [85.56, 100.0, 85.56, 98.89], "sadl": [88.89, 100.0, 84.44, 100.0]},
    "LeWM": {"baseline": [52.22, 41.11, 43.33, 80.0], "sadl": [75.56, 63.33, 53.33, 96.67]},
}
SEEDS = {
    "INTACT": {"baseline": [93.33, 86.67, 97.50], "sadl": [93.33, 95.00, 91.67]},
    "LeWM": {"baseline": [60.83, 50.83, 50.83], "sadl": [63.33, 81.67, 71.67]},
}

def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)

def text(d, xy, s, size=26, bold=False, fill=INK, anchor="la"):
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor)

def ymap(v, top, bottom):
    return bottom - (v / 100.0) * (bottom - top)

def panel_macro(d, x0, x1, top, bottom, labels, title):
    text(d, (x0, 30), title, 30, True)
    # grid and y labels
    for v in range(0, 101, 20):
        y = ymap(v, top, bottom)
        d.line([(x0 + 60, y), (x1 - 20, y)], fill=GRID, width=2)
        text(d, (x0 + 48, y), str(v), 22, False, "#5B6670", "rm")
    # bars: INTACT, LeWM, 2 bars each
    group_w = (x1 - x0 - 70) / 2
    centers = [x0 + 70 + group_w * (i + 0.5) for i in range(2)]
    bw = 82
    for i, model in enumerate(["INTACT", "LeWM"]):
        for j, arm in enumerate(["baseline", "sadl"]):
            v = MACRO[model][arm]
            cx = centers[i] + (-1 if j == 0 else 1) * (bw * 0.62)
            y = ymap(v, top, bottom)
            d.rounded_rectangle([cx - bw / 2, y, cx + bw / 2, bottom], radius=4, fill=BASE if arm == "baseline" else SADL)
            text(d, (cx, y + 18), f"{v:.2f}", 23, True, "white", "ma")
        # per-seed dots, jittered
        for j, arm in enumerate(["baseline", "sadl"]):
            cx = centers[i] + (-1 if j == 0 else 1) * (bw * 0.62)
            for k, v in enumerate(SEEDS[model][arm]):
                yy = ymap(v, top, bottom)
                xx = cx + (k - 1) * 17
                d.ellipse([xx - 5, yy - 5, xx + 5, yy + 5], fill="white", outline=INK, width=2)
        text(d, (centers[i], bottom + 14), model, 27, True, INK, "ma")


def panel_task(d, x0, x1, top, bottom, labels, title):
    text(d, (x0, 30), title, 30, True)
    for v in range(0, 101, 20):
        y = ymap(v, top, bottom)
        d.line([(x0 + 60, y), (x1 - 15, y)], fill=GRID, width=2)
        text(d, (x0 + 48, y), str(v), 22, False, "#5B6670", "rm")
    group_w = (x1 - x0 - 70) / 4
    centers = [x0 + 70 + group_w * (i + 0.5) for i in range(4)]
    bw = 52
    for i, task in enumerate(TASKS):
        for m, model in enumerate(["INTACT", "LeWM"]):
            for j, arm in enumerate(["baseline", "sadl"]):
                v = TASK[model][arm][i]
                cx = centers[i] + (m - 0.5) * 112 + (j - 0.5) * 51
                y = ymap(v, top, bottom)
                d.rectangle([cx - bw / 2 + 1, y, cx + bw / 2 - 1, bottom], fill=(BASE if arm == "baseline" else SADL))
                d.rectangle([cx - bw / 2 + 1, y, cx + bw / 2 - 1, bottom], fill=None, outline="#1F4E63" if arm == "sadl" else None, width=2)
        text(d, (centers[i], bottom + 14), task, 25, True, INK, "ma")

def legend(d, labels):
    y = 118
    d.rectangle([80, y - 18, 112, y + 10], fill=BASE)
    text(d, (122, y - 19), labels["baseline"], 24)
    d.rectangle([330, y - 18, 362, y + 10], fill=SADL)
    text(d, (372, y - 19), labels["sadl"], 24)
    text(d, (560, y - 19), labels["dots"], 22, False, "#5B6670")

def make(labels, path):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    legend(d, labels)
    panel_macro(d, 60, 930, 200, 790, labels, labels["panel_a"])
    panel_task(d, 1040, 1970, 200, 790, labels, labels["panel_b"])
    im.save(path, dpi=(300, 300))

EN = {
    "panel_a": "(a) Macro success",
    "panel_b": "(b) Per-task success",
    "macro_y": "Success (%)",
    "task_y": "Success (%)",
    "baseline": "Baseline",
    "sadl": "SADL",
    "dots": "Open circles: training seeds 3072, 3073, 3074",
}
FR = {
    "panel_a": "(a) Réussite macro",
    "panel_b": "(b) Réussite par tâche",
    "macro_y": "Réussite (%)",
    "task_y": "Réussite (%)",
    "baseline": "Référence",
    "sadl": "SADL",
    "dots": "Cercles ouverts : graines d'entraînement 3072, 3073, 3074",
}

make(EN, OUT / "fig1_en.png")
make(FR, OUT / "fig1_fr.png")
print("wrote", OUT / "fig1_en.png", OUT / "fig1_fr.png")
