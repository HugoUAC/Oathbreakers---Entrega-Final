import pygame
import os

from cliente import *

SPRITE_DIR = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "sprites"
)

SPRITE_FILES = {
    "floor": "floor.png",
    "wall": "wall.png",
    "player": "player.png",
    "enemy": "enemy.png",
    "chest": "chest.png",
}

def load_sprites():
    sprites = {}

    for key, fname in SPRITE_FILES.items():
        path = os.path.join(SPRITE_DIR, fname)

        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()

            sprites[key] = pygame.transform.scale(
                img,
                (TILE, TILE)
            )
        else:
            sprites[key] = None

    return sprites