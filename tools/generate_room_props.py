"""Генерация пиксельных объектов криогенного отсека."""

from pathlib import Path
import random

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "images" / "props"

rng = random.Random(701)

BLACK = "#080e18"
DEEP = "#101a27"
DARK = "#172535"
STEEL_DARK = "#233547"
STEEL = "#30465a"
STEEL_MID = "#425d71"
STEEL_LIGHT = "#627c8b"
SILVER = "#8fa5af"
WHITE = "#d1e4eb"

CYAN = "#49e5fa"
CYAN_LIGHT = "#c1f9ff"
BLUE = "#167f9c"
BLUE_DARK = "#16435d"
BLUE_DEEP = "#0c3149"

YELLOW = "#dfaa45"
YELLOW_DARK = "#86602c"
RED = "#e65256"
RED_DARK = "#752f3c"
GREEN = "#61edb3"
GREEN_DARK = "#1d8068"
ORANGE = "#ff9852"


def create_image(width, height):
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def save(image, folder, name):
    directory = OUTPUT / folder
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    image.save(path)
    print(f"Создано: {path.relative_to(ROOT)}")


def panel(draw, box, color=STEEL):
    x1, y1, x2, y2 = box

    draw.rectangle(box, fill=BLACK)

    draw.rectangle(
        (x1 + 1, y1 + 1, x2 - 1, y2 - 1),
        fill=color,
    )

    draw.line(
        (x1 + 2, y1 + 1, x2 - 2, y1 + 1),
        fill=STEEL_LIGHT,
    )

    draw.line(
        (x1 + 1, y1 + 2, x1 + 1, y2 - 2),
        fill=STEEL_MID,
    )

    draw.line(
        (x1 + 2, y2 - 1, x2 - 2, y2 - 1),
        fill=DEEP,
    )


def bolt(draw, x, y):
    draw.rectangle((x, y, x + 1, y + 1), fill=BLACK)
    draw.point((x, y), fill=SILVER)


def vent(draw, x, y, width, rows):
    for index in range(rows):
        yy = y + index * 3
        draw.line((x, yy, x + width, yy), fill=BLACK)
        draw.line(
            (x, yy + 1, x + width, yy + 1),
            fill=STEEL_MID,
        )


def warning(draw, x, y, width):
    draw.rectangle((x, y, x + width, y + 4), fill=DEEP)

    for offset in range(0, width - 3, 6):
        draw.line(
            (x + offset, y + 4, x + offset + 4, y),
            fill=YELLOW,
            width=2,
        )


def generate_capsule(damaged=False):
    image, draw = create_image(54, 90)

    # Внешние опоры.
    for x in (3, 44):
        panel(draw, (x, 14, x + 6, 76), STEEL_DARK)

        draw.line(
            (x + 2, 18, x + 2, 70),
            fill=STEEL_LIGHT,
        )

        for y in (22, 41, 60):
            panel(draw, (x - 1, y, x + 7, y + 5))

    # Задняя металлическая конструкция.
    draw.polygon(
        [
            (13, 2), (40, 2),
            (48, 10), (48, 76),
            (41, 84), (12, 84),
            (5, 76), (5, 10),
        ],
        fill=BLACK,
    )

    draw.polygon(
        [
            (14, 4), (39, 4),
            (46, 11), (46, 74),
            (40, 81), (13, 81),
            (7, 74), (7, 11),
        ],
        fill=STEEL_MID,
    )

    # Внутренняя камера.
    draw.rounded_rectangle(
        (9, 9, 44, 75),
        radius=10,
        fill=DEEP,
        outline=SILVER,
    )

    draw.rounded_rectangle(
        (11, 11, 42, 73),
        radius=9,
        fill=BLACK,
        outline=STEEL_LIGHT,
    )

    # Стекло с градиентом и затемнением у краёв.
    mask = Image.new("L", image.size, 0)
    mask_draw = ImageDraw.Draw(mask)

    mask_draw.rounded_rectangle(
        (13, 13, 40, 70),
        radius=7,
        fill=255,
    )

    glass = Image.new("RGBA", image.size)
    glass_draw = ImageDraw.Draw(glass)

    for y in range(13, 71):
        for x in range(13, 41):
            center = 1.0 - abs(x - 26.5) / 15
            vertical = (y - 13) / 58

            if damaged:
                color = (
                    int(11 + center * 8),
                    int(37 + center * 33 + vertical * 7),
                    int(53 + center * 34 + vertical * 9),
                )
            else:
                color = (
                    int(9 + center * 13),
                    int(51 + center * 66 + vertical * 19),
                    int(76 + center * 71 + vertical * 26),
                )

            glass_draw.point((x, y), fill=color)

    image.paste(glass, (0, 0), mask)

    draw = ImageDraw.Draw(image)

    # Внутренние элементы камеры.
    draw.line((16, 22, 16, 60), fill=BLUE)
    draw.line((37, 22, 37, 60), fill=BLUE_DARK)

    for y in (24, 36, 48, 60):
        draw.line((15, y, 19, y), fill=BLUE_DARK)
        draw.line((34, y, 38, y), fill=BLUE_DARK)

    # Подголовник.
    draw.rounded_rectangle(
        (21, 18, 32, 28),
        radius=4,
        fill=BLUE_DARK,
        outline=BLUE,
    )

    draw.line((23, 20, 30, 20), fill=STEEL_MID)

    # Внутренние кольца.
    draw.arc((16, 30, 37, 47), 185, 355, fill=BLUE)
    draw.arc((16, 45, 37, 62), 5, 175, fill=BLUE)

    # Блики стекла.
    if not damaged:
        draw.line((17, 19, 17, 44), fill="#52b9cc")
        draw.line((18, 16, 23, 14), fill="#76d4df")
        draw.line((19, 30, 19, 39), fill="#3797aa")

        draw.line((34, 49, 34, 61), fill="#319eb5")
        draw.line((30, 64, 34, 62), fill="#51adc0")

        draw.arc(
            (15, 14, 38, 68),
            270,
            340,
            fill="#62baca",
        )

    # Мелкие пузырьки.
    for _ in range(21 if not damaged else 7):
        x = rng.randint(17, 36)
        y = rng.randint(20, 64)

        color = rng.choice(
            [BLUE, "#63c9da", "#328ca1"]
        )

        draw.point((x, y), fill=color)

    # Трещины повреждённой капсулы.
    if damaged:
        cracks = [
            [(28, 34), (24, 28), (25, 23), (20, 17)],
            [(28, 34), (34, 30), (36, 24), (39, 21)],
            [(28, 34), (31, 42), (29, 48), (35, 57)],
            [(28, 34), (22, 37), (19, 44), (14, 47)],
            [(28, 34), (25, 42), (26, 52), (21, 60)],
            [(24, 28), (19, 27), (16, 23)],
            [(31, 42), (36, 43), (39, 48)],
            [(25, 23), (29, 19), (30, 15)],
        ]

        for points in cracks:
            draw.line(points, fill="#87adbb")

        draw.polygon(
            [(25, 33), (29, 30), (32, 34), (29, 38), (25, 36)],
            fill=DEEP,
            outline=STEEL_LIGHT,
        )

        draw.line((16, 56, 24, 54), fill=BLUE)
        draw.line((24, 54, 32, 57), fill=BLUE)
        draw.line((32, 57, 38, 54), fill=BLUE)

    # Боковые направляющие.
    for x in (8, 42):
        draw.rectangle((x, 18, x + 3, 63), fill=STEEL_DARK)
        draw.line((x, 18, x, 63), fill=SILVER)

        for y in (20, 39, 58):
            draw.rectangle(
                (x, y, x + 3, y + 4),
                fill=STEEL_LIGHT,
            )

    # Верхняя крышка.
    panel(draw, (10, 2, 43, 12), STEEL)
    panel(draw, (15, 0, 38, 7), STEEL_MID)

    draw.rectangle((19, 2, 34, 5), fill=BLACK)

    light = RED if damaged else CYAN

    draw.rectangle((21, 3, 32, 4), fill=light)

    bolt(draw, 12, 5)
    bolt(draw, 40, 5)

    # Нижний механизм.
    panel(draw, (7, 68, 46, 83), STEEL_DARK)
    panel(draw, (12, 71, 41, 80), STEEL)

    vent(draw, 15, 73, 10, 2)

    draw.rectangle((29, 73, 38, 77), fill=BLACK)
    draw.rectangle((30, 74, 34, 76), fill=light)

    draw.point((37, 75), fill=YELLOW)

    # Основание.
    panel(draw, (4, 81, 49, 88), STEEL_MID)

    warning(draw, 15, 83, 25)

    for x in (7, 44):
        bolt(draw, x, 84)

    for x in (5, 46):
        draw.line((x, 27, x, 36), fill=light)
        draw.line((x, 47, x, 55), fill=light)

    name = "capsule_damaged.png" if damaged else "capsule.png"
    save(image, "cryogenic", name)


def generate_terminal():
    image, draw = create_image(46, 52)

    # Опора.
    panel(draw, (14, 25, 31, 46), STEEL_DARK)
    panel(draw, (18, 29, 27, 45), STEEL_MID)
    panel(draw, (8, 44, 37, 50), STEEL)

    # Корпус монитора.
    panel(draw, (2, 1, 43, 31), STEEL_MID)
    panel(draw, (5, 4, 40, 27), DEEP)

    draw.rectangle((7, 6, 38, 25), fill="#092d3d")

    # Линии развёртки.
    for y in range(7, 25, 2):
        draw.line((8, y, 37, y), fill="#0d3a4b")

    # Верхняя строка монитора.
    draw.line((9, 8, 23, 8), fill=CYAN)
    draw.line((27, 8, 35, 8), fill=BLUE)

    # Схема помещения.
    draw.rectangle((9, 11, 20, 21), outline=BLUE)
    draw.rectangle((12, 14, 16, 18), outline=CYAN)
    draw.line((16, 16, 19, 16), fill=GREEN)

    # Данные.
    for y, width in ((12, 10), (15, 7), (18, 12), (21, 5)):
        draw.line((24, y, 24 + width, y), fill=CYAN)

    # Индикаторы.
    draw.point((35, 29), fill=GREEN)
    draw.point((38, 29), fill=CYAN)

    for x in (4, 40):
        bolt(draw, x, 2)

    # Клавиатура.
    draw.polygon(
        [(5, 30), (40, 30), (44, 40), (1, 40)],
        fill=BLACK,
    )

    draw.polygon(
        [(6, 31), (39, 31), (42, 38), (3, 38)],
        fill=STEEL_MID,
    )

    for y in (33, 35, 37):
        for x in range(7, 31, 3):
            draw.line((x, y, x + 1, y), fill=DEEP)

    draw.rectangle((33, 33, 38, 36), fill=GREEN_DARK)
    draw.line((34, 34, 37, 34), fill=GREEN)

    save(image, "machinery", "terminal.png")


def generate_generator():
    image, draw = create_image(68, 66)

    # Задняя рама и трубки.
    for x in (5, 53):
        panel(draw, (x, 3, x + 9, 56), STEEL_DARK)

        for y in range(8, 53, 8):
            panel(draw, (x - 1, y, x + 10, y + 4))

        draw.line((x + 3, 5, x + 3, 53), fill=STEEL_LIGHT)

    panel(draw, (11, 5, 56, 58), STEEL_MID)
    panel(draw, (14, 9, 53, 54), STEEL_DARK)

    # Верхняя панель.
    panel(draw, (18, 1, 49, 12), STEEL)
    warning(draw, 23, 4, 22)

    # Энергетическая камера.
    draw.ellipse((17, 13, 50, 46), fill=BLACK)
    draw.ellipse((19, 15, 48, 44), fill=STEEL_LIGHT)
    draw.ellipse((21, 17, 46, 42), fill=DEEP)

    draw.ellipse(
        (23, 19, 44, 40),
        fill=BLUE_DARK,
        outline=CYAN,
    )

    draw.ellipse(
        (26, 22, 41, 37),
        fill=BLUE,
        outline=CYAN,
    )

    draw.ellipse((29, 25, 38, 34), fill=CYAN)
    draw.ellipse((31, 27, 36, 32), fill=CYAN_LIGHT)

    # Крепления реактора.
    for box in (
        (31, 13, 36, 20),
        (31, 39, 36, 46),
        (17, 27, 24, 32),
        (43, 27, 50, 32),
    ):
        panel(draw, box, STEEL_MID)

    # Вентиляция и индикаторы.
    vent(draw, 18, 48, 13, 2)

    draw.rectangle((36, 47, 49, 53), fill=BLACK)
    draw.line((38, 49, 46, 49), fill=GREEN)
    draw.line((38, 51, 43, 51), fill=BLUE)

    # Основание.
    panel(draw, (2, 56, 65, 64), STEEL)
    panel(draw, (9, 57, 25, 63), STEEL_MID)
    panel(draw, (42, 57, 58, 63), STEEL_MID)

    for x in (5, 27, 39, 61):
        bolt(draw, x, 59)

    for x in (7, 58):
        draw.line((x, 17, x, 22), fill=ORANGE)
        draw.line((x, 33, x, 38), fill=CYAN)

    save(image, "machinery", "generator.png")


def generate_crate(variant=0):
    image, draw = create_image(44, 40)

    base = STEEL if variant == 0 else "#4e514c"
    bright = STEEL_LIGHT if variant == 0 else "#83816a"

    # Верхняя грань.
    draw.polygon(
        [(1, 9), (8, 1), (35, 1), (42, 9)],
        fill=STEEL_LIGHT,
        outline=BLACK,
    )

    draw.polygon(
        [(5, 8), (10, 3), (33, 3), (38, 8)],
        fill=base,
    )

    draw.line((11, 4, 32, 4), fill=bright)

    # Передняя грань.
    panel(draw, (1, 9, 42, 37), base)
    panel(draw, (6, 13, 37, 33), STEEL_DARK)

    # Усиленные углы.
    for x in (3, 35):
        panel(draw, (x, 10, x + 5, 36), base)

        bolt(draw, x + 2, 12)
        bolt(draw, x + 2, 32)

    # Диагональные крепления.
    draw.line((10, 15, 33, 31), fill=DEEP, width=3)
    draw.line((10, 31, 33, 15), fill=DEEP, width=3)

    draw.line((10, 14, 33, 30), fill=bright)
    draw.line((10, 30, 33, 14), fill=bright)

    # Замок.
    panel(draw, (16, 19, 27, 26), base)
    draw.rectangle((19, 21, 24, 23), fill=BLACK)

    draw.line(
        (20, 22, 23, 22),
        fill=CYAN if variant == 0 else YELLOW,
    )

    # Нижняя кромка.
    draw.line((5, 37, 38, 37), fill=BLACK)
    draw.line((7, 35, 36, 35), fill=STEEL_MID)

    for _ in range(8):
        x = rng.randint(10, 33)
        y = rng.randint(10, 17)
        draw.point((x, y), fill=STEEL_MID)

    save(image, "containers", f"crate_{variant}.png")


def generate_medical():
    image, draw = create_image(48, 38)

    # Верхняя крышка.
    draw.polygon(
        [(2, 9), (9, 2), (38, 2), (45, 9)],
        fill="#8da5ad",
        outline=BLACK,
    )

    draw.line((10, 4, 37, 4), fill=WHITE)

    panel(draw, (1, 9, 46, 35), "#718994")
    panel(draw, (5, 12, 42, 32), "#9db2b9")

    draw.line((6, 14, 41, 14), fill=WHITE)

    for x in (3, 39):
        panel(draw, (x, 10, x + 5, 34), STEEL)

    # Медицинский символ.
    draw.rectangle((16, 16, 31, 30), fill=GREEN_DARK)
    draw.rectangle((21, 17, 26, 29), fill=GREEN)
    draw.rectangle((18, 21, 29, 25), fill=GREEN)

    # Индикаторы.
    draw.rectangle((10, 18, 13, 25), fill=DEEP)
    draw.line((11, 20, 12, 20), fill=GREEN)
    draw.line((11, 23, 12, 23), fill=CYAN)

    draw.line((34, 18, 34, 27), fill=STEEL_MID)

    # Ручка.
    panel(draw, (17, 3, 30, 8), STEEL_DARK)
    draw.line((20, 5, 27, 5), fill=BLACK)

    save(image, "containers", "medical.png")


def main():
    generate_capsule()
    generate_capsule(damaged=True)

    generate_terminal()
    generate_generator()

    generate_crate(0)
    generate_crate(1)
    generate_medical()

    print("\nГенерация оборудования завершена.")


if __name__ == "__main__":
    main()
