"""Генератор пиксельных текстур космической станции."""

from pathlib import Path
import random

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
TILES = ROOT / "assets" / "tiles"

for folder in ("floors", "walls", "doors", "decorations"):
    (TILES / folder).mkdir(parents=True, exist_ok=True)


# Цветовая палитра.
BLACK = "#080e18"
DEEP = "#101a27"
DARK = "#172535"
STEEL_DARK = "#233547"
STEEL = "#30465a"
STEEL_MID = "#425d71"
STEEL_LIGHT = "#627c8b"
SILVER = "#8fa5af"

CYAN = "#49e5fa"
CYAN_LIGHT = "#c1f9ff"
BLUE = "#167f9c"
BLUE_DARK = "#16435d"

YELLOW = "#dfaa45"
YELLOW_DARK = "#86602c"

RED = "#e65256"
GREEN = "#61edb3"


def create(width=32, height=32, color=DEEP):
    image = Image.new(
        "RGBA",
        (width, height),
        color,
    )

    return image, ImageDraw.Draw(image)


def save(image, folder, name):
    path = TILES / folder / name
    image.save(path)
    print(f"Создан: {folder}/{name}")


def panel(draw, x, y, w, h, fill):
    draw.rectangle(
        (x, y, x + w - 1, y + h - 1),
        fill=BLACK,
    )

    draw.rectangle(
        (x + 1, y + 1, x + w - 2, y + h - 2),
        fill=fill,
    )

    draw.line(
        (x + 1, y + 1, x + w - 2, y + 1),
        fill=STEEL_MID,
    )

    draw.line(
        (x + 1, y + 1, x + 1, y + h - 2),
        fill=STEEL,
    )

    draw.line(
        (x + 2, y + h - 2, x + w - 2, y + h - 2),
        fill=DARK,
    )


def bolt(draw, x, y):
    draw.rectangle(
        (x, y, x + 1, y + 1),
        fill=BLACK,
    )

    draw.point((x, y), fill=STEEL_MID)


def generate_floor(index):
    rng = random.Random(3000 + index)

    palettes = [
        ("#263748", "#2a3c4f", "#344a5b"),
        ("#243647", "#293b4c", "#344859"),
        ("#283a4b", "#2c4051", "#364c5f"),
        ("#273849", "#2a3e4e", "#354a5c"),
        ("#233546", "#293b4d", "#314657"),
        ("#26394b", "#2a3e50", "#34495a"),
    ]

    base, middle, highlight = palettes[index]

    image, draw = create(color="#111d2b")

    draw.rectangle(
        (1, 1, 30, 30),
        fill=base,
    )

    # Скошенные углы бронеплитки.
    draw.polygon(
        [
            (4, 1),
            (27, 1),
            (30, 4),
            (30, 27),
            (27, 30),
            (4, 30),
            (1, 27),
            (1, 4),
        ],
        fill=middle,
    )

    draw.line((4, 1, 27, 1), fill=highlight)
    draw.line((1, 4, 1, 27), fill=highlight)

    draw.line((4, 30, 27, 30), fill="#1a2a3b")
    draw.line((30, 4, 30, 27), fill="#19293a")

    draw.line((1, 4, 4, 1), fill=highlight)
    draw.line((27, 1, 30, 4), fill=highlight)

    # Внутренние технологические швы.
    if index in (1, 4):
        draw.line((8, 6, 23, 6), fill="#233648")
        draw.line((8, 7, 23, 7), fill=highlight)

    if index in (2, 5):
        draw.line((6, 22, 11, 27), fill="#203143")
        draw.line((7, 22, 12, 27), fill=highlight)

    for x, y in (
        (4, 4),
        (26, 4),
        (4, 26),
        (26, 26),
    ):
        bolt(draw, x, y)

    # Пиксельная неоднородность металла.
    for _ in range(24):
        x = rng.randint(6, 25)
        y = rng.randint(6, 25)

        draw.point(
            (x, y),
            fill=rng.choice([base, highlight, middle]),
        )

    # Небольшие царапины.
    for _ in range(rng.randint(1, 3)):
        x = rng.randint(7, 21)
        y = rng.randint(7, 23)

        draw.line(
            (x, y, x + rng.randint(2, 5), y - 1),
            fill=base,
        )

    return image


for index in range(6):
    save(
        generate_floor(index),
        "floors",
        f"floor_{index}.png",
    )


# Повреждённая плитка.
image = generate_floor(2)
draw = ImageDraw.Draw(image)

cracks = [
    [(9, 1), (12, 8), (10, 12), (17, 16),
     (15, 21), (23, 27), (24, 31)],
    [(10, 12), (5, 16), (1, 15)],
    [(17, 16), (22, 13), (28, 14), (31, 11)],
    [(15, 21), (10, 25), (8, 31)],
]

for crack in cracks:
    draw.line(crack, fill="#101c29", width=1)

draw.polygon(
    [(13, 13), (17, 15), (20, 18), (15, 20), (12, 17)],
    fill="#162536",
)

save(image, "floors", "floor_damaged.png")


# Вентиляционная решётка.
image = generate_floor(3)
draw = ImageDraw.Draw(image)

panel(draw, 4, 4, 24, 24, STEEL_DARK)

draw.rectangle((7, 7, 24, 24), fill=BLACK)

for y in range(8, 25, 3):
    draw.line((7, y, 24, y), fill=STEEL_MID)
    draw.line((7, y + 1, 24, y + 1), fill=STEEL_DARK)

for x in (9, 21):
    draw.line((x, 7, x, 24), fill=STEEL)

save(image, "floors", "floor_vent.png")


# Предупреждающая напольная разметка.
image = generate_floor(0)
draw = ImageDraw.Draw(image)

draw.rectangle((0, 12, 31, 19), fill="#151e27")

for x in range(-8, 40, 10):
    draw.polygon(
        [(x, 19), (x + 4, 19),
         (x + 10, 12), (x + 6, 12)],
        fill=YELLOW,
    )

draw.line((0, 11, 31, 11), fill=STEEL_MID)
draw.line((0, 20, 31, 20), fill=BLACK)

save(image, "floors", "floor_warning.png")


def base_wall():
    image, draw = create(32, 48, BLACK)

    # Верхняя плоскость.
    draw.rectangle((0, 0, 31, 12), fill="#24394c")
    draw.line((0, 0, 31, 0), fill=STEEL_MID)
    draw.line((0, 2, 31, 2), fill=STEEL)
    draw.line((0, 11, 31, 11), fill=BLACK)

    panel(draw, 1, 3, 30, 8, STEEL_DARK)

    for x in (4, 26):
        bolt(draw, x, 5)

    # Передняя часть стены.
    draw.rectangle((0, 13, 31, 42), fill=DARK)

    panel(draw, 1, 13, 30, 28, STEEL_DARK)

    # Основание.
    draw.rectangle((0, 40, 31, 46), fill="#111b28")
    draw.line((0, 40, 31, 40), fill=STEEL_MID)
    draw.line((0, 42, 31, 42), fill=STEEL)
    draw.line((0, 47, 31, 47), fill=BLACK)

    for x in (3, 26):
        bolt(draw, x, 43)

    return image, draw


# Базовая стеновая панель.
image, draw = base_wall()

panel(draw, 5, 17, 22, 19, STEEL_DARK)

draw.line((8, 20, 23, 20), fill=STEEL)
draw.line((8, 22, 20, 22), fill=STEEL)

for x in (8, 12, 16, 20):
    draw.rectangle(
        (x, 29, x + 1, 32),
        fill=DEEP,
    )

save(image, "walls", "wall_basic.png")


# Стена с техническими трубами.
image, draw = base_wall()

draw.rectangle((2, 16, 29, 37), fill=DEEP)

for y, color in (
    (17, "#5c7582"),
    (24, "#765541"),
    (31, "#385268"),
):
    draw.rectangle((0, y, 31, y + 4), fill=BLACK)
    draw.rectangle((0, y + 1, 31, y + 3), fill=color)

    draw.line((0, y + 1, 31, y + 1), fill=STEEL_LIGHT)
    draw.line((0, y + 3, 31, y + 3), fill=DARK)

    for x in (5, 23):
        draw.rectangle(
            (x, y - 1, x + 3, y + 5),
            fill=STEEL_DARK,
            outline=BLACK,
        )
        draw.line(
            (x + 1, y, x + 1, y + 4),
            fill=STEEL_LIGHT,
        )

save(image, "walls", "wall_pipes.png")


# Стена с вентиляцией.
image, draw = base_wall()

panel(draw, 4, 16, 24, 22, STEEL_DARK)
draw.rectangle((7, 19, 24, 34), fill=BLACK)

for y in range(20, 35, 3):
    draw.line((7, y, 24, y), fill=STEEL_MID)
    draw.line((7, y + 1, 24, y + 1), fill=STEEL_DARK)

draw.rectangle((23, 16, 25, 17), fill=GREEN)

save(image, "walls", "wall_vent.png")


# Осветительный модуль.
image, draw = base_wall()

panel(draw, 3, 16, 26, 13, DARK)

draw.rectangle((5, 18, 26, 26), fill=BLUE_DARK)
draw.rectangle((6, 19, 25, 24), fill=BLUE)
draw.rectangle((7, 20, 24, 23), fill=CYAN)
draw.rectangle((8, 20, 23, 21), fill=CYAN_LIGHT)

for x in (11, 20):
    draw.line((x, 19, x, 24), fill=BLUE)

for x in range(6, 27, 4):
    draw.rectangle((x, 32, x + 1, 35), fill=BLACK)

save(image, "walls", "wall_light.png")


# Боковая стена.
image, draw = create(24, 32, BLACK)

draw.rectangle((2, 0, 22, 31), fill=STEEL_DARK)
draw.rectangle((4, 0, 17, 31), fill=DARK)

panel(draw, 4, 1, 14, 30, STEEL_DARK)

draw.line((20, 0, 20, 31), fill=STEEL_LIGHT)
draw.line((21, 0, 21, 31), fill=STEEL)
draw.line((22, 0, 22, 31), fill=BLACK)

for y in (5, 24):
    bolt(draw, 7, y)

for y in range(11, 21, 3):
    draw.line((7, y, 14, y), fill=DEEP)

save(image, "walls", "wall_side.png")


# Нижняя стена.
image, draw = create(32, 18, BLACK)

draw.rectangle((0, 1, 31, 16), fill=STEEL_DARK)
draw.line((0, 1, 31, 1), fill=STEEL_LIGHT)
draw.line((0, 3, 31, 3), fill=STEEL)

panel(draw, 1, 5, 30, 11, DARK)

for x in (4, 26):
    bolt(draw, x, 8)

save(image, "walls", "wall_bottom.png")


# Дверь космического шлюза.
image, draw = create(64, 48, BLACK)

# Внешняя рама.
draw.rectangle((1, 0, 62, 47), fill=STEEL_DARK)
draw.rectangle((4, 2, 59, 47), fill=DEEP)

draw.polygon(
    [(6, 47), (6, 12), (13, 5),
     (50, 5), (57, 12), (57, 47)],
    fill=STEEL_MID,
    outline=BLACK,
)

draw.polygon(
    [(10, 47), (10, 14), (16, 9),
     (47, 9), (53, 14), (53, 47)],
    fill=BLACK,
)

# Две створки шлюза.
for x in (11, 33):
    draw.rectangle(
        (x, 15, x + 19, 46),
        fill=STEEL,
        outline=BLACK,
    )

    panel(draw, x + 2, 17, 16, 17, STEEL_MID)

    draw.rectangle(
        (x + 4, 20, x + 13, 26),
        fill=DEEP,
    )

    draw.rectangle(
        (x + 5, 21, x + 12, 24),
        fill=BLUE_DARK,
    )

    draw.line(
        (x + 5, 21, x + 12, 21),
        fill=BLUE,
    )

    draw.rectangle(
        (x + 2, 36, x + 17, 43),
        fill=DARK,
    )

    for px in range(x + 3, x + 16, 4):
        draw.line(
            (px, 42, px + 3, 37),
            fill=YELLOW,
        )

draw.rectangle((30, 14, 33, 46), fill=BLACK)
draw.line((30, 16, 30, 44), fill=STEEL_LIGHT)
draw.line((33, 16, 33, 44), fill=STEEL_MID)

# Индикатор над шлюзом.
draw.rectangle((20, 4, 43, 10), fill=BLACK)
draw.rectangle((22, 5, 41, 8), fill="#3d1e2b")
draw.rectangle((24, 6, 39, 7), fill=RED)

# Механизмы по бокам.
for x in (2, 56):
    panel(draw, x, 18, 6, 25, STEEL)

    draw.rectangle(
        (x + 2, 21, x + 3, 30),
        fill=BLACK,
    )

    draw.line(
        (x + 2, 22, x + 2, 27),
        fill=YELLOW,
    )

save(image, "doors", "airlock_closed.png")

print()
print("Генерация графических ресурсов завершена.")
