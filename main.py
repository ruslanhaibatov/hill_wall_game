# -*- coding: utf-8 -*-
"""
"Прогулка по холмам" — 3D игра на Python (движок Ursina).

Ходьба от первого лица по холмистой местности, сбор кристаллов.
Упор сделан на стабильность и производительность: без теней,
без лишних тяжёлых коллайдеров, умеренное число объектов.

Управление:
    W A S D   — движение
    Пробел    — прыжок
    Мышь      — обзор камеры
    Esc       — выход
"""

import math
import random

from ursina import (
    Ursina, Entity, Sky, Text, color, application,
    time, distance, Vec3, DirectionalLight, AmbientLight, window
)
from ursina.prefabs.first_person_controller import FirstPersonController


app = Ursina()

window.title = "Прогулка по холмам"
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = True

random.seed(42)

WORLD_HALF_SIZE = 40
NUM_HILLS = 10
NUM_TREES = 32
NUM_ROCKS = 16
NUM_COLLECTIBLES = 12


# --- Небо и свет (без теней — для стабильного FPS) -------------------------
Sky()
AmbientLight(color=color.rgba(200, 200, 220, 0.6))
sun = DirectionalLight(y=25, z=3)
sun.look_at(Vec3(1, -1, 1))


# --- Земля -------------------------------------------------------------
ground = Entity(
    model="plane",
    scale=(WORLD_HALF_SIZE * 2 + 20, 1, WORLD_HALF_SIZE * 2 + 20),
    color=color.rgb(64, 128, 58),
    collider="mesh",
    texture="white_cube",
    texture_scale=(80, 80),
)


# --- Холмы ---------------------------------------------------------------
hills = []
for _ in range(NUM_HILLS):
    hx = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
    hz = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
    hw = random.uniform(8, 16)
    hh = random.uniform(3, 6)
    shade = random.uniform(-14, 14)
    hill = Entity(
        model="sphere",
        position=(hx, -hh * 0.55, hz),
        scale=(hw, hh, hw),
        color=color.rgb(int(70 + shade), int(130 + shade), int(60 + shade)),
        collider="mesh",
    )
    hills.append(hill)


def too_close_to_hill(x, z, margin=3):
    for h in hills:
        if math.hypot(x - h.x, z - h.z) < (h.scale_x / 2 + margin):
            return True
    return False


# --- Деревья -------------------------------------------------------------
for _ in range(NUM_TREES):
    tx, tz = 0.0, 0.0
    for _attempt in range(10):
        tx = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
        tz = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
        if not too_close_to_hill(tx, tz, margin=1) or random.random() < 0.15:
            break

    trunk_h = random.uniform(1.6, 2.6)
    Entity(
        model="cube",
        position=(tx, trunk_h / 2, tz),
        scale=(0.35, trunk_h, 0.35),
        color=color.rgb(92, 60, 36),
        collider="box",
    )
    leaves_r = random.uniform(1.1, 1.8)
    Entity(
        model="sphere",
        position=(tx, trunk_h + leaves_r * 0.65, tz),
        scale=leaves_r * 2,
        color=color.rgb(40, 115, 45),
    )


# --- Камни -----------------------------------------------------------
for _ in range(NUM_ROCKS):
    rx = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
    rz = random.uniform(-WORLD_HALF_SIZE, WORLD_HALF_SIZE)
    rs = random.uniform(0.5, 1.3)
    grey = random.randint(90, 150)
    Entity(
        model="sphere",
        position=(rx, rs * 0.3, rz),
        scale=(rs, rs * 0.7, rs),
        color=color.rgb(grey, grey, grey),
        collider="mesh",
    )


# --- Кристаллы ---------------------------------------------------------
collectibles = []
for _ in range(NUM_COLLECTIBLES):
    cx = random.uniform(-WORLD_HALF_SIZE + 5, WORLD_HALF_SIZE - 5)
    cz = random.uniform(-WORLD_HALF_SIZE + 5, WORLD_HALF_SIZE - 5)
    gem = Entity(
        model="sphere",
        position=(cx, random.uniform(1.3, 2.2), cz),
        scale=0.5,
        color=color.rgb(255, 210, 0),
    )
    gem.base_y = gem.y
    collectibles.append(gem)


# --- Игрок ---------------------------------------------------------------
player = FirstPersonController(
    position=(0, 6, 0),
    speed=7,
    jump_height=2.2,
    gravity=1.0,
)


# --- Интерфейс ---------------------------------------------------------
score = 0
elapsed_time = 0.0

score_text = Text(
    text=f"Кристаллы: {score}/{NUM_COLLECTIBLES}",
    position=(-0.85, 0.45),
    scale=1.6,
    background=True,
)

hint_text = Text(
    text="WASD - движение | ПРОБЕЛ - прыжок | МЫШЬ - обзор | ESC - выход",
    origin=(0, 0),
    position=(0, 0.46),
    scale=1.1,
    background=True,
)

win_text = Text(
    text="Все кристаллы собраны!",
    origin=(0, 0),
    position=(0, 0.15),
    scale=2.2,
    color=color.rgb(255, 210, 0),
    background=True,
)
win_text.enabled = False


def update():
    global score, elapsed_time
    elapsed_time += time.dt

    for gem in collectibles:
        if not gem.enabled:
            continue
        gem.rotation_y += time.dt * 90
        gem.y = gem.base_y + math.sin(elapsed_time * 3 + gem.x) * 0.15

        if distance(player.position, gem.position) < 1.6:
            gem.enabled = False
            score += 1
            score_text.text = f"Кристаллы: {score}/{NUM_COLLECTIBLES}"
            if score >= NUM_COLLECTIBLES:
                win_text.enabled = True

    if player.y < -20:
        player.position = (0, 6, 0)


def input(key):
    if key == "escape":
        application.quit()


app.run()
