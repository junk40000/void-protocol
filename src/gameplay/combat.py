"""Игровой процесс Void Protocol."""

import math
import random

import pygame

from src.ui.background import create_glow


V = pygame.Vector2

WHITE = (224, 239, 246)
CYAN = (62, 225, 251)
GREEN = (79, 235, 156)
RED = (246, 73, 87)
ORANGE = (255, 169, 66)
PURPLE = (185, 115, 255)
DARK = (10, 19, 30)
STEEL = (61, 86, 106)


LEVELS = [
    ("ПРОБУЖДЕНИЕ", "СШИТЫЙ", (220, 76, 83)),
    ("ЗАРАЖЕНИЕ", "МАТКА", (92, 205, 108)),
    ("БЛОКИРОВКА", "СТРАЖ МК-IV", (238, 149, 59)),
    ("ПЕРЕГРУЗКА", "ТИТАН", (246, 71, 45)),
    ("ПРОТОКОЛ БЕЗДНА", "НУЛЕВОЙ ОРГАНИЗМ", (181, 91, 239)),
]

UPGRADES = [
    ("Усиленные патроны", "+40% к урону"),
    ("Реактивные ботинки", "+35 к скорости"),
    ("Наноброня", "+40 брони"),
    ("Регенерация", "+50 здоровья"),
    ("Ускоритель", "+25% скорострельности"),
    ("Расширенный магазин", "+8 патронов"),
    ("Вампиризм", "+5 HP за убийство"),
    ("Двойной выстрел", "+1 снаряд за выстрел"),
    ("Антиматерия", "+20 к максимальному HP"),
]


def player_sprite(frame):
    image = pygame.Surface((24, 30), pygame.SRCALPHA)

    def rect(color, x, y, w, h):
        pygame.draw.rect(image, color, (x, y, w, h))

    outline = (8, 17, 28)
    shadow = (92, 119, 139)
    metal = (157, 181, 198)
    armor = (218, 232, 237)
    bright = (246, 253, 255)

    leg = 1 if frame else 0

    rect(outline, 4, 10, 16, 14)
    rect(shadow, 5, 11, 14, 12)

    for x, offset in ((6, leg), (13, 1 - leg)):
        rect(outline, x - 1, 20 + offset, 7, 8)
        rect(metal, x, 21 + offset, 5, 5)
        rect(armor, x, 21 + offset, 4, 3)
        rect(outline, x, 26 + offset, 5, 2)
        rect(shadow, x, 26 + offset, 4, 1)

    rect(outline, 5, 12, 14, 11)
    rect(metal, 6, 13, 12, 9)
    rect(armor, 7, 13, 10, 7)

    rect(outline, 8, 15, 8, 5)
    rect((19, 83, 110), 9, 16, 6, 3)
    rect(CYAN, 10, 16, 4, 2)
    rect(bright, 11, 16, 2, 1)

    for x in (2, 18):
        rect(outline, x - 1, 12, 6, 10)
        rect(metal, x, 13, 4, 8)
        rect(armor, x, 13, 4, 5)
        rect(RED, x, 15, 4, 1)
        rect(shadow, x, 19, 4, 2)

    rect(outline, 5, 2, 14, 13)
    rect(outline, 4, 5, 16, 7)
    rect(armor, 6, 3, 12, 10)
    rect(metal, 5, 5, 14, 7)
    rect(bright, 7, 3, 9, 2)
    rect(armor, 7, 5, 10, 8)

    rect(outline, 6, 6, 13, 6)
    rect((17, 74, 106), 7, 7, 11, 4)
    rect((29, 157, 195), 8, 7, 10, 3)
    rect(CYAN, 9, 7, 8, 2)
    rect(bright, 10, 7, 4, 1)

    rect(RED, 5, 6, 2, 4)
    rect(shadow, 9, 12, 6, 1)

    return pygame.transform.scale(image, (48, 60))


def enemy_sprite(kind, boss, color):
    image = pygame.Surface((32, 32), pygame.SRCALPHA)

    black = (15, 12, 23)
    dark = tuple(int(c * 0.42) for c in color)
    mid = tuple(int(c * 0.73) for c in color)
    light = tuple(min(255, c + 42) for c in color)

    def rect(c, x, y, w, h):
        pygame.draw.rect(image, c, (x, y, w, h))

    def poly(c, points):
        pygame.draw.polygon(image, c, points)

    for x in (7, 19):
        rect(black, x, 19, 7, 11)
        rect(dark, x + 1, 20, 5, 8)
        rect(mid, x + 1, 21, 3, 5)
        rect(black, x - 1, 28, 8, 3)

    for x in (2, 24):
        rect(black, x, 12, 6, 13)
        rect(dark, x + 1, 13, 4, 10)
        rect(color, x + 1, 14, 3, 5)

    poly(black, [(7, 9), (25, 9), (24, 24), (8, 24)])
    poly(dark, [(8, 10), (24, 10), (22, 23), (10, 23)])
    poly(mid, [(10, 11), (22, 11), (20, 21), (12, 21)])

    for y in (14, 17, 20):
        rect(dark, 10, y, 12, 1)

    rect(black, 8, 3, 16, 12)
    rect(dark, 9, 4, 14, 10)
    rect(color, 10, 4, 11, 7)
    rect(light, 12, 4, 7, 2)

    rect(black, 10, 8, 13, 4)
    rect((255, 225, 112), 11, 9, 4, 2)
    rect((255, 225, 112), 18, 9, 4, 2)

    rect(black, 12, 12, 8, 3)

    for x in (13, 15, 17, 19):
        rect(WHITE, x, 12, 1, 2)

    if kind == 1:
        poly(color, [(6, 14), (1, 6), (10, 11)])
        poly(color, [(26, 14), (31, 6), (22, 11)])

    if kind == 2:
        rect(STEEL, 2, 10, 7, 8)
        rect(STEEL, 23, 10, 7, 8)
        rect(ORANGE, 4, 13, 3, 2)
        rect(ORANGE, 25, 13, 3, 2)

    if boss:
        poly(black, [(10, 9), (3, 0), (15, 6)])
        poly(black, [(22, 9), (29, 0), (17, 6)])
        poly(light, [(10, 8), (5, 2), (13, 7)])
        poly(light, [(22, 8), (27, 2), (19, 7)])

        rect(black, 12, 16, 8, 7)
        rect(color, 13, 17, 6, 5)
        rect(WHITE, 15, 18, 2, 3)

        for x in (2, 23):
            rect(mid, x, 11, 7, 6)
            rect(light, x, 11, 7, 2)

    size = 96 if boss else (42 if kind == 1 else 52)

    return pygame.transform.scale(image, (size, size))


class Combat:
    def __init__(self, room, fonts):
        self.room = room
        self.fonts = fonts
        self.bounds = room.bounds.copy()

        self.obstacles = [
            item.footprint.copy()
            for item in room.props.items
        ]

        self.frames = [
            player_sprite(False),
            player_sprite(True),
        ]

        self.sprites = {}

        self.blue_glow = create_glow(30, (24, 196, 255), 65)
        self.red_glow = create_glow(20, (255, 76, 39), 80)

        self.reset()

    def reset(self):
        self.p = V(self.bounds.center)
        self.aim = V(1, 0)

        self.hp = 100
        self.max_hp = 100
        self.armor = 50

        self.damage = 23
        self.speed = 250
        self.magazine = 18
        self.ammo = self.magazine

        self.shot_delay = 0.16
        self.shot_timer = 0
        self.reload = 0
        self.dash_cd = 0
        self.invulnerable = 0
        self.dash_time = 0
        self.dash_dir = V(1, 0)

        self.lifesteal = 0
        self.projectiles = 1

        self.level = 1
        self.kills = 0
        self.score = 0
        self.time = 0

        self.enemies = []
        self.bullets = []
        self.particles = []
        self.pickups = []
        self.options = []

        self.walking = False
        self.mode = "fight"

        self.start_level()

    def start_level(self):
        self.remaining = 4 + self.level * 2
        self.spawn_timer = 1.3
        self.boss_spawned = False
        self.banner = 2.2
        self.enemies.clear()
        self.bullets.clear()
        self.mode = "fight"

    def valid(self, p, radius):
        rect = pygame.Rect(0, 0, radius * 2, radius * 2)
        rect.center = (round(p.x), round(p.y))

        return (
            self.bounds.contains(rect)
            and not any(rect.colliderect(o) for o in self.obstacles)
        )

    def move(self, p, delta, radius):
        steps = max(1, math.ceil(delta.length() / 7))

        for _ in range(steps):
            a = p + V(delta.x / steps, 0)
            if self.valid(a, radius):
                p.x = a.x

            b = p + V(0, delta.y / steps)
            if self.valid(b, radius):
                p.y = b.y

    def spawn(self, boss=False):
        radius = 30 if boss else 16

        for _ in range(100):
            p = V(
                random.randint(105, 1170),
                random.randint(155, 635),
            )

            if p.distance_to(self.p) > 260 and self.valid(p, radius):
                break
        else:
            return False

        kind = random.randrange(3)
        color = LEVELS[self.level - 1][2]

        if not boss:
            color = [
                (194, 70, 85),
                (132, 177, 73),
                (166, 103, 202),
            ][kind]

        key = (kind, boss, color)

        if key not in self.sprites:
            self.sprites[key] = enemy_sprite(kind, boss, color)

        hp = (
            190 + self.level * 95
            if boss else 28 + self.level * 8
        )

        speed = (
            65 + self.level * 8
            if boss else [85, 134, 72][kind] + self.level * 6
        )

        self.enemies.append({
            "p": p,
            "hp": hp,
            "max": hp,
            "speed": speed,
            "boss": boss,
            "kind": kind,
            "sprite": self.sprites[key],
            "radius": radius,
            "timer": 1.3,
            "hit": 0,
            "phase": random.random() * 6,
            "color": color,
        })

        self.burst(p, color, 14)
        return True

    def burst(self, p, color, count):
        for _ in range(count):
            velocity = V(random.uniform(30, 180), 0)
            velocity.rotate_ip(random.uniform(0, 360))

            self.particles.append([
                V(p), velocity, random.uniform(0.15, 0.48),
                color, random.randint(2, 5),
            ])

    def fire(self):
        if self.shot_timer > 0 or self.reload > 0:
            return

        if self.ammo <= 0:
            self.reload = 1.2
            return

        self.ammo -= 1
        self.shot_timer = self.shot_delay

        origin = self.p + self.aim * 27

        for i in range(self.projectiles):
            offset = (i - (self.projectiles - 1) / 2) * 8
            direction = self.aim.rotate(offset + random.uniform(-2, 2))

            self.bullets.append({
                "p": V(origin),
                "v": direction * 780,
                "enemy": False,
                "damage": self.damage,
                "life": 1.8,
            })

        self.burst(origin, CYAN, 4)

        if self.ammo == 0:
            self.reload = 1.2

    def take_damage(self, damage):
        if self.invulnerable > 0:
            return

        absorbed = min(self.armor, damage)
        self.armor -= absorbed
        self.hp -= damage - absorbed
        self.invulnerable = 0.65

        self.burst(self.p, RED, 14)

        if self.hp <= 0:
            self.hp = 0
            self.mode = "dead"

    def enemy_fire(self, enemy):
        delta = self.p - enemy["p"]

        if delta.length_squared() == 0:
            return

        direction = delta.normalize()

        if enemy["boss"]:
            if self.level == 1:
                angles = [-25, 0, 25]
            elif self.level == 2:
                angles = list(range(0, 360, 45))
            elif self.level == 3:
                angles = [-35, -17, 0, 17, 35]
            elif self.level == 4:
                angles = list(range(0, 360, 30))
            else:
                angles = list(range(0, 360, 24))

            speed = 180 + self.level * 17
        else:
            angles = [0]
            speed = 220

        for angle in angles:
            self.bullets.append({
                "p": V(enemy["p"]),
                "v": direction.rotate(angle) * speed,
                "enemy": True,
                "damage": 8 + self.level,
                "life": 4,
            })

    def handle_key(self, key):
        if self.mode in ("dead", "victory"):
            if key in (pygame.K_RETURN, pygame.K_r):
                self.reset()
            return

        if self.mode == "upgrade":
            keys = (pygame.K_1, pygame.K_2, pygame.K_3)

            if key in keys:
                self.apply_upgrade(self.options[keys.index(key)])
                self.level += 1
                self.hp = min(self.max_hp, self.hp + 25)
                self.ammo = self.magazine
                self.reload = 0
                self.start_level()
            return

        if key == pygame.K_r and self.ammo < self.magazine:
            if self.reload <= 0:
                self.reload = 1.2

        if key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            if self.dash_cd <= 0:
                keys = pygame.key.get_pressed()

                direction = V(
                    int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
                    int(keys[pygame.K_s]) - int(keys[pygame.K_w]),
                )

                self.dash_dir = (
                    direction.normalize()
                    if direction.length_squared() else V(self.aim)
                )

                self.dash_time = 0.15
                self.dash_cd = 1.6
                self.invulnerable = 0.35

    def apply_upgrade(self, number):
        if number == 0:
            self.damage = int(self.damage * 1.4)
        elif number == 1:
            self.speed += 35
        elif number == 2:
            self.armor += 40
        elif number == 3:
            self.hp = min(self.max_hp, self.hp + 50)
        elif number == 4:
            self.shot_delay *= 0.75
        elif number == 5:
            self.magazine += 8
        elif number == 6:
            self.lifesteal += 5
        elif number == 7:
            self.projectiles += 1
        elif number == 8:
            self.max_hp += 20
            self.hp += 20

    def update(self, dt, mouse):
        if self.mode != "fight":
            return

        self.time += dt
        self.banner = max(0, self.banner - dt)
        self.invulnerable = max(0, self.invulnerable - dt)
        self.shot_timer = max(0, self.shot_timer - dt)
        self.dash_cd = max(0, self.dash_cd - dt)

        if self.reload > 0:
            self.reload -= dt

            if self.reload <= 0:
                self.reload = 0
                self.ammo = self.magazine

        keys = pygame.key.get_pressed()

        movement = V(
            int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
            int(keys[pygame.K_s]) - int(keys[pygame.K_w]),
        )

        self.walking = bool(movement.length_squared())

        if self.walking:
            movement.normalize_ip()

        if mouse is not None:
            aim = V(mouse) - self.p

            if aim.length_squared() > 1:
                self.aim = aim.normalize()

        if self.dash_time > 0:
            self.dash_time -= dt
            self.move(self.p, self.dash_dir * 820 * dt, 15)
            self.burst(self.p, CYAN, 3)
        else:
            self.move(self.p, movement * self.speed * dt, 15)

        if pygame.mouse.get_pressed()[0]:
            self.fire()

        self.spawn_timer -= dt

        if self.remaining > 0 and self.spawn_timer <= 0:
            if self.spawn():
                self.remaining -= 1
                self.spawn_timer = max(0.4, 1.1 - self.level * 0.11)

        if not self.enemies and self.remaining == 0:
            if not self.boss_spawned:
                if self.spawn(True):
                    self.boss_spawned = True
            else:
                self.bullets.clear()

                if self.level == 5:
                    self.mode = "victory"
                else:
                    self.options = random.sample(range(len(UPGRADES)), 3)
                    self.mode = "upgrade"
                return

        for enemy in self.enemies:
            enemy["hit"] = max(0, enemy["hit"] - dt)
            enemy["timer"] -= dt

            delta = self.p - enemy["p"]
            distance = delta.length()

            if distance > 0:
                direction = delta.normalize()

                if enemy["kind"] != 2 or enemy["boss"] or distance > 250:
                    velocity = direction * enemy["speed"] * dt
                    old = V(enemy["p"])

                    self.move(
                        enemy["p"],
                        velocity,
                        enemy["radius"],
                    )

                    if enemy["p"].distance_to(old) < 0.1:
                        side = direction.rotate(
                            90 if math.sin(self.time + enemy["phase"]) > 0
                            else -90
                        )

                        self.move(
                            enemy["p"],
                            side * enemy["speed"] * dt,
                            enemy["radius"],
                        )

            if distance < enemy["radius"] + 18:
                self.take_damage(18 if enemy["boss"] else 10)

            if enemy["boss"] or enemy["kind"] == 2:
                if enemy["timer"] <= 0:
                    self.enemy_fire(enemy)
                    enemy["timer"] = (
                        max(0.85, 2 - self.level * 0.18)
                        if enemy["boss"] else 2.3
                    )

        for bullet in self.bullets[:]:
            bullet["life"] -= dt

            step = bullet["v"] * dt
            steps = max(1, math.ceil(step.length() / 7))
            remove = bullet["life"] <= 0

            for _ in range(steps):
                if remove:
                    break

                bullet["p"] += step / steps
                p = bullet["p"]

                if not self.bounds.collidepoint(p):
                    remove = True
                    break

                if any(o.collidepoint(p) for o in self.obstacles):
                    self.burst(p, ORANGE, 3)
                    remove = True
                    break

                if bullet["enemy"]:
                    if p.distance_to(self.p) < 17:
                        self.take_damage(bullet["damage"])
                        remove = True
                else:
                    for enemy in self.enemies[:]:
                        if p.distance_to(enemy["p"]) < enemy["radius"] + 4:
                            enemy["hp"] -= bullet["damage"]
                            enemy["hit"] = 0.08

                            self.burst(p, enemy["color"], 7)
                            remove = True

                            if enemy["hp"] <= 0:
                                self.enemies.remove(enemy)

                                self.kills += 1
                                self.score += 500 if enemy["boss"] else 100

                                self.hp = min(
                                    self.max_hp,
                                    self.hp + self.lifesteal,
                                )

                                self.burst(enemy["p"], RED, 22)

                                if random.random() < 0.23:
                                    self.pickups.append(V(enemy["p"]))

                            break

            if remove:
                self.bullets.remove(bullet)

        for pickup in self.pickups[:]:
            if pickup.distance_to(self.p) < 34 and self.hp < self.max_hp:
                self.hp = min(self.max_hp, self.hp + 25)
                self.pickups.remove(pickup)
                self.burst(pickup, GREEN, 13)

        for particle in self.particles:
            particle[0] += particle[1] * dt
            particle[1] *= 0.92
            particle[2] -= dt

        self.particles = [
            particle for particle in self.particles
            if particle[2] > 0
        ]

    def text(self, surface, value, size, color, x, y, center=False):
        self.fonts.draw(
            surface,
            str(value),
            size,
            color,
            (int(x), int(y)),
            bold=True,
            center=center,
        )

    @staticmethod
    def bar(surface, x, y, width, height, value, maximum, color):
        pygame.draw.rect(
            surface, (20, 33, 46),
            (x, y, width, height),
            border_radius=3,
        )

        amount = int(width * max(0, min(1, value / maximum)))

        if amount:
            pygame.draw.rect(
                surface, color,
                (x, y, amount, height),
                border_radius=3,
            )

    def draw_player(self, surface):
        p = self.p

        pygame.draw.ellipse(
            surface, (11, 22, 31),
            (int(p.x - 22), int(p.y + 13), 44, 15),
        )

        frame = int(self.time * 9) % 2 if self.walking else 0
        image = self.frames[frame]

        if self.aim.x < 0:
            image = pygame.transform.flip(image, True, False)

        if self.invulnerable > 0 and int(self.time * 18) % 2:
            image = image.copy()
            image.set_alpha(160)

        bob = math.sin(self.time * 5) * 1.5

        surface.blit(
            image,
            image.get_rect(
                center=(int(p.x), int(p.y - 5 + bob)),
            ),
        )

        a = p + self.aim * 7
        b = p + self.aim * 32
        c = p + self.aim * 22

        pygame.draw.line(surface, (5, 12, 22), a, b, 12)
        pygame.draw.line(surface, (101, 133, 149), a, b, 7)
        pygame.draw.line(surface, (29, 48, 67), a, c, 5)
        pygame.draw.line(surface, CYAN, c, b, 2)

        if self.shot_timer > self.shot_delay * 0.7:
            surface.blit(
                self.blue_glow,
                self.blue_glow.get_rect(center=b),
            )

            pygame.draw.circle(surface, WHITE, b, 5)

    def draw_hud(self, surface):
        pygame.draw.rect(
            surface, DARK, (18, 36, 268, 85),
            border_radius=8,
        )

        pygame.draw.rect(
            surface, STEEL, (18, 36, 268, 85),
            1, border_radius=8,
        )

        self.text(surface, "HP", 15, RED, 30, 44)

        self.bar(
            surface, 67, 49, 146, 11,
            self.hp, self.max_hp, RED,
        )

        self.text(
            surface, f"{self.hp}", 15, WHITE, 225, 43,
        )

        self.text(surface, "БР", 15, CYAN, 30, 67)

        self.bar(
            surface, 67, 72, 146, 11,
            self.armor, max(50, self.armor), CYAN,
        )

        self.text(surface, self.armor, 15, WHITE, 225, 66)

        self.text(surface, "SHIFT", 12, WHITE, 30, 94)

        self.bar(
            surface, 85, 98, 165, 7,
            1.6 - self.dash_cd, 1.6, GREEN,
        )

        pygame.draw.rect(
            surface, DARK, (1010, 25, 245, 86),
            border_radius=8,
        )

        self.text(
            surface, f"ЭТАП {self.level} / 5",
            20, CYAN, 1025, 34,
        )

        self.text(
            surface, f"УНИЧТОЖЕНО: {self.kills}",
            15, WHITE, 1025, 63,
        )

        self.text(
            surface, f"ОЧКИ: {self.score}",
            15, ORANGE, 1025, 84,
        )

        pygame.draw.rect(
            surface, DARK, (1005, 615, 250, 78),
            border_radius=8,
        )

        self.text(surface, "P-12", 20, CYAN, 1020, 626)

        ammo = (
            "ПЕРЕЗАРЯДКА"
            if self.reload > 0
            else f"{self.ammo} / {self.magazine}"
        )

        self.text(
            surface, ammo, 20,
            ORANGE if self.reload > 0 else WHITE,
            1020, 655,
        )

        self.text(
            surface, "WASD — движение    ЛКМ — огонь    R — перезарядка",
            14, WHITE, 30, 661,
        )

        if self.banner > 0:
            pygame.draw.rect(
                surface, DARK,
                (400, 126, 480, 62),
                border_radius=8,
            )

            self.text(
                surface,
                f"ЭТАП {self.level}: {LEVELS[self.level - 1][0]}",
                24, CYAN, 640, 157, True,
            )

        for enemy in self.enemies:
            if enemy["boss"]:
                self.text(
                    surface,
                    LEVELS[self.level - 1][1],
                    20, RED, 640, 30, True,
                )

                self.bar(
                    surface, 410, 48, 460, 14,
                    enemy["hp"], enemy["max"], RED,
                )

    def draw_overlay(self, surface):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        shade.fill((3, 9, 19, 212))
        surface.blit(shade, (0, 0))

        if self.mode == "upgrade":
            self.text(
                surface, "ЭТАП ЗАВЕРШЁН",
                42, GREEN, 640, 140, True,
            )

            self.text(
                surface, "ВЫБЕРИТЕ МОДИФИКАЦИЮ",
                24, WHITE, 640, 202, True,
            )

            for index, number in enumerate(self.options):
                x = 110 + index * 360
                color = (CYAN, GREEN, PURPLE)[index]

                pygame.draw.rect(
                    surface, (16, 31, 46),
                    (x, 264, 340, 220),
                    border_radius=12,
                )

                pygame.draw.rect(
                    surface, color,
                    (x, 264, 340, 220),
                    2, border_radius=12,
                )

                name, description = UPGRADES[number]

                self.text(
                    surface, f"[ {index + 1} ]",
                    34, color, x + 170, 305, True,
                )

                self.text(
                    surface, name,
                    20, WHITE, x + 170, 365, True,
                )

                self.text(
                    surface, description,
                    17, color, x + 170, 419, True,
                )

            self.text(
                surface, "Нажмите 1, 2 или 3",
                22, WHITE, 640, 550, True,
            )

        else:
            victory = self.mode == "victory"

            self.text(
                surface,
                "ПРОТОКОЛ ВЫПОЛНЕН" if victory else "СИГНАЛ ПОТЕРЯН",
                48, GREEN if victory else RED,
                640, 200, True,
            )

            self.text(
                surface,
                "Источник заражения уничтожен"
                if victory else "Система жизнеобеспечения отключена",
                24, WHITE, 640, 278, True,
            )

            self.text(
                surface,
                f"Этап: {self.level}/5     Уничтожено: {self.kills}",
                24, CYAN, 640, 350, True,
            )

            self.text(
                surface, f"ОЧКИ: {self.score}",
                30, ORANGE, 640, 406, True,
            )

            self.text(
                surface, "ENTER — начать заново",
                24, WHITE, 640, 500, True,
            )

            self.text(
                surface, "ESC — пауза и выход в меню",
                18, STEEL, 640, 552, True,
            )

    def draw(self, surface, mouse):
        for pickup in self.pickups:
            x, y = round(pickup.x), round(pickup.y)

            pygame.draw.rect(
                surface, DARK, (x - 14, y - 12, 28, 24),
                border_radius=4,
            )

            pygame.draw.rect(
                surface, GREEN, (x - 3, y - 8, 6, 16),
            )

            pygame.draw.rect(
                surface, GREEN, (x - 8, y - 3, 16, 6),
            )

        for enemy in self.enemies:
            p = enemy["p"]
            sprite = enemy["sprite"]

            if enemy["hit"] > 0:
                sprite = sprite.copy()
                sprite.fill(
                    (120, 120, 120),
                    special_flags=pygame.BLEND_RGB_ADD,
                )

            bob = math.sin(self.time * 9 + enemy["phase"]) * 2

            rect = sprite.get_rect(
                center=(int(p.x), int(p.y + bob)),
            )

            pygame.draw.ellipse(
                surface, (11, 21, 30),
                (rect.left + 3, rect.bottom - 10, rect.width - 6, 13),
            )

            surface.blit(sprite, rect)

            if not enemy["boss"]:
                self.bar(
                    surface, rect.centerx - 20, rect.top - 7,
                    40, 4, enemy["hp"], enemy["max"], RED,
                )

        self.draw_player(surface)

        for bullet in self.bullets:
            p = bullet["p"]
            v = bullet["v"].normalize()

            if bullet["enemy"]:
                surface.blit(
                    self.red_glow,
                    self.red_glow.get_rect(center=p),
                )

                pygame.draw.circle(surface, ORANGE, p, 6)
                pygame.draw.circle(surface, WHITE, p, 2)
            else:
                pygame.draw.line(surface, CYAN, p - v * 15, p, 4)
                pygame.draw.line(surface, WHITE, p - v * 8, p, 2)

        for p, velocity, life, color, size in self.particles:
            pygame.draw.rect(
                surface, color,
                (round(p.x), round(p.y), size, size),
            )

        self.draw_hud(surface)

        if self.mode != "fight":
            self.draw_overlay(surface)

        elif mouse is not None:
            x, y = int(mouse[0]), int(mouse[1])

            pygame.draw.circle(surface, WHITE, (x, y), 10, 1)

            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pygame.draw.line(
                    surface, CYAN,
                    (x + dx * 6, y + dy * 6),
                    (x + dx * 15, y + dy * 15),
                    2,
                )
