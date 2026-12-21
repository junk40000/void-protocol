"""Генератор графического ресурса исследовательского корабля HELIOS-7."""

from pathlib import Path
import random

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "images" / "ships"
OUTPUT.mkdir(parents=True, exist_ok=True)

WIDTH = 256
HEIGHT = 128

rng = random.Random(777)

image = Image.new(
    "RGBA",
    (WIDTH, HEIGHT),
    (0, 0, 0, 0),
)

draw = ImageDraw.Draw(image)


# Палитра металлических поверхностей.
OUTLINE = "#0b101b"
BLACK = "#101927"
SHADOW = "#182434"
DARK = "#233447"
DARK_STEEL = "#30465b"
STEEL = "#435d72"
MID = "#5b7587"
LIGHT = "#78919d"
SILVER = "#9cafb6"
WHITE = "#c0cdd0"
HIGHLIGHT = "#e1eaeb"

CYAN = "#4ce7ff"
BLUE = "#147ca3"
BLUE_DARK = "#12435f"

ORANGE = "#e6843e"
RED = "#e74b57"
YELLOW = "#f2ba65"


def polygon(points, fill, outline=None):
    draw.polygon(points, fill=fill, outline=outline)


def rect(x1, y1, x2, y2, fill, outline=None):
    draw.rectangle(
        (x1, y1, x2, y2),
        fill=fill,
        outline=outline,
    )


def line(points, color, width=1):
    draw.line(points, fill=color, width=width)


def panel(x, y, w, h, color):
    """Металлическая панель с объёмными краями."""

    rect(x, y, x + w, y + h, color, OUTLINE)

    line(
        [(x + 1, y + 1), (x + w - 1, y + 1)],
        LIGHT,
    )

    line(
        [(x + 1, y + 2), (x + 1, y + h - 1)],
        MID,
    )

    line(
        [(x + 1, y + h - 1), (x + w - 1, y + h - 1)],
        SHADOW,
    )


def engine(x, y, length, height):
    """Сопло и корпус энергетического двигателя."""

    rect(
        x + 7,
        y - 2,
        x + length,
        y + height + 2,
        BLACK,
        OUTLINE,
    )

    rect(
        x + 9,
        y,
        x + length - 1,
        y + height,
        DARK_STEEL,
    )

    rect(
        x + 3,
        y + 1,
        x + 15,
        y + height - 1,
        DARK,
        OUTLINE,
    )

    rect(
        x,
        y + 3,
        x + 6,
        y + height - 3,
        BLACK,
        OUTLINE,
    )

    rect(
        x + 1,
        y + 4,
        x + 3,
        y + height - 4,
        CYAN,
    )

    rect(
        x + 4,
        y + 4,
        x + 5,
        y + height - 4,
        BLUE,
    )

    rect(
        x + 10,
        y + 1,
        x + length - 4,
        y + 3,
        LIGHT,
    )

    for px in range(x + 12, x + length - 4, 4):
        line(
            [(px, y + 4), (px, y + height - 2)],
            SHADOW,
        )

        line(
            [(px + 1, y + 4), (px + 1, y + height - 2)],
            STEEL,
        )


# Антенны и дальние элементы силуэта.
line([(85, 30), (66, 7)], STEEL, 2)
line([(67, 8), (53, 8)], MID)
line([(154, 35), (163, 14)], DARK_STEEL, 2)
line([(162, 15), (171, 15)], SILVER)

line([(120, 89), (104, 119)], DARK_STEEL, 2)
line([(104, 118), (91, 118)], MID)

rect(52, 7, 54, 9, RED)
rect(170, 14, 172, 16, CYAN)

# Основной внутренний каркас.
polygon(
    [
        (33, 47),
        (67, 29),
        (152, 28),
        (199, 45),
        (233, 57),
        (244, 64),
        (231, 73),
        (192, 85),
        (143, 100),
        (68, 98),
        (33, 80),
    ],
    BLACK,
    OUTLINE,
)

# Технические переходы между модулями.
for x in (64, 81, 110, 140, 157):
    rect(x, 23, x + 7, 105, DARK, OUTLINE)
    rect(x + 2, 25, x + 4, 102, STEEL)

# Верхнее боковое крыло.
polygon(
    [
        (43, 43),
        (51, 19),
        (88, 12),
        (145, 18),
        (184, 37),
        (153, 49),
        (77, 50),
    ],
    DARK_STEEL,
    OUTLINE,
)

polygon(
    [
        (53, 34),
        (58, 21),
        (87, 15),
        (142, 21),
        (171, 35),
        (145, 40),
        (82, 42),
    ],
    MID,
    SHADOW,
)

polygon(
    [
        (58, 21),
        (88, 15),
        (139, 21),
        (151, 27),
        (91, 23),
    ],
    SILVER,
)

# Нижнее боковое крыло.
polygon(
    [
        (43, 85),
        (51, 109),
        (88, 116),
        (145, 110),
        (184, 91),
        (153, 79),
        (77, 78),
    ],
    DARK,
    OUTLINE,
)

polygon(
    [
        (53, 94),
        (58, 107),
        (87, 113),
        (142, 107),
        (171, 93),
        (145, 88),
        (82, 86),
    ],
    STEEL,
    SHADOW,
)

polygon(
    [
        (58, 107),
        (88, 113),
        (139, 107),
        (151, 101),
        (91, 105),
    ],
    DARK_STEEL,
)

# Секции верхнего и нижнего крыла.
for x in range(78, 144, 12):
    line(
        [(x, 20), (x - 5, 37)],
        DARK_STEEL,
    )

    line(
        [(x, 108), (x - 5, 91)],
        SHADOW,
    )

# Красные опознавательные полосы.
polygon(
    [(92, 16), (102, 17), (94, 39), (84, 39)],
    "#a14448",
    DARK,
)

polygon(
    [(92, 112), (102, 111), (94, 89), (84, 89)],
    "#77383e",
    DARK,
)

# Четыре двигателя.
engine(32, 22, 45, 16)
engine(32, 90, 45, 16)
engine(17, 45, 49, 16)
engine(17, 67, 49, 16)

# Дополнительные блоки двигателя.
for y in (23, 91):
    panel(63, y, 23, 14, STEEL)

    for i in range(4):
        rect(
            67 + i * 4,
            y + 4,
            68 + i * 4,
            y + 10,
            BLACK,
        )

# Технические фермы.
for x in range(73, 156, 9):
    line(
        [(x, 42), (x + 6, 48)],
        MID,
    )

    line(
        [(x, 86), (x + 6, 80)],
        DARK_STEEL,
    )

# Основной корпус.
polygon(
    [
        (45, 48),
        (84, 38),
        (150, 37),
        (199, 47),
        (238, 57),
        (249, 64),
        (238, 71),
        (199, 81),
        (150, 91),
        (84, 90),
        (45, 80),
    ],
    DARK,
    OUTLINE,
)

# Верхний освещённый борт.
polygon(
    [
        (50, 49),
        (85, 40),
        (149, 39),
        (198, 49),
        (236, 59),
        (242, 63),
        (51, 63),
    ],
    MID,
    SHADOW,
)

# Нижний затемнённый борт.
polygon(
    [
        (51, 65),
        (242, 65),
        (236, 69),
        (198, 79),
        (149, 89),
        (85, 88),
        (50, 79),
    ],
    DARK_STEEL,
    SHADOW,
)

# Центральная бронированная секция.
polygon(
    [
        (60, 53),
        (88, 45),
        (150, 45),
        (193, 53),
        (225, 64),
        (193, 75),
        (150, 83),
        (88, 83),
        (60, 75),
    ],
    LIGHT,
    OUTLINE,
)

polygon(
    [
        (62, 65),
        (220, 65),
        (192, 74),
        (149, 81),
        (89, 81),
        (62, 74),
    ],
    STEEL,
)

# Центральный технический канал.
rect(43, 59, 194, 69, BLACK, OUTLINE)
rect(48, 61, 192, 66, DARK_STEEL)

for x in range(54, 182, 6):
    rect(x, 62, x + 2, 65, DARK)

    if x % 12 == 6:
        rect(x, 62, x + 1, 63, BLUE)

# Бронированные блоки.
for x in (78, 98, 118, 138):
    panel(x, 46, 18, 12, MID)
    panel(x, 70, 18, 11, DARK_STEEL)

    rect(x + 4, 49, x + 13, 50, SILVER)
    rect(x + 4, 73, x + 13, 74, STEEL)

# Окна жилых секций.
for x in range(90, 158, 5):
    rect(x, 41, x + 2, 42, BLACK)

    if rng.random() > 0.18:
        rect(
            x,
            41,
            x + 1,
            41,
            rng.choice([CYAN, WHITE, YELLOW]),
        )

    rect(x, 85, x + 2, 86, BLACK)

    if rng.random() > 0.3:
        rect(x, 85, x + 1, 85, BLUE)

# Нос корабля.
polygon(
    [
        (156, 49),
        (190, 50),
        (218, 56),
        (245, 64),
        (218, 72),
        (190, 78),
        (156, 79),
        (169, 64),
    ],
    MID,
    OUTLINE,
)

polygon(
    [
        (169, 64),
        (245, 64),
        (218, 72),
        (190, 77),
        (158, 78),
    ],
    DARK_STEEL,
)

polygon(
    [
        (163, 51),
        (190, 52),
        (219, 58),
        (202, 59),
        (169, 56),
    ],
    SILVER,
)

# Панорамный командный мостик.
polygon(
    [
        (174, 54),
        (193, 55),
        (213, 61),
        (219, 64),
        (212, 68),
        (193, 73),
        (174, 74),
        (182, 64),
    ],
    BLACK,
    OUTLINE,
)

polygon(
    [
        (179, 56),
        (192, 57),
        (209, 62),
        (211, 63),
        (184, 63),
    ],
    BLUE_DARK,
)

polygon(
    [
        (181, 57),
        (192, 58),
        (205, 61),
        (185, 61),
    ],
    CYAN,
)

polygon(
    [
        (184, 65),
        (211, 65),
        (207, 67),
        (191, 70),
        (179, 71),
    ],
    BLUE_DARK,
)

line([(191, 56), (191, 72)], BLACK, 2)
line([(201, 59), (201, 69)], BLACK)

# Носовые сенсоры.
line([(223, 61), (236, 63)], SILVER)
line([(223, 67), (236, 65)], DARK)
rect(239, 63, 242, 64, CYAN)

# Радиаторы.
for y in (53, 70):
    rect(49, y, 69, y + 5, SHADOW)

    for x in range(51, 68, 3):
        rect(x, y + 1, x + 1, y + 4, STEEL)

# Мелкая детализация.
for _ in range(110):
    x = rng.randint(81, 156)
    y = rng.choice([
        rng.randint(47, 56),
        rng.randint(72, 79),
    ])

    color = rng.choice([
        DARK_STEEL,
        LIGHT,
        STEEL,
        SILVER,
    ])

    draw.point((x, y), fill=color)

# Царапины корпуса.
for _ in range(15):
    x = rng.randint(80, 152)
    y = rng.choice([
        rng.randint(48, 56),
        rng.randint(72, 77),
    ])

    line(
        [(x, y), (x + rng.randint(2, 5), y - 1)],
        SHADOW,
    )

# Бортовые аварийные огни.
for x, y in [
    (58, 19),
    (58, 109),
    (144, 21),
    (144, 107),
]:
    rect(x - 1, y - 1, x + 1, y + 1, BLACK)
    rect(x, y, x + 1, y + 1, RED)

# Маркировка H-7.
draw.text(
    (111, 49),
    "H-7",
    fill=WHITE,
)

# Сохраняем оригинальный спрайт.
image.save(OUTPUT / "helios_7.png")

print("Графический ресурс успешно создан.")
print("Файл:", OUTPUT / "helios_7.png")
print("Размер:", image.size)
