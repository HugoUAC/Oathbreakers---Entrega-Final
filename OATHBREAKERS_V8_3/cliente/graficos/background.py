import pygame
import random

from cliente import *

def make_bg():
    bg = pygame.Surface((WIN_W, WIN_H))
    bg.fill(C_STONE)

    rng = random.Random(42)

    # Partículas prateadas frias — cinzento-azulado (inspirado no WALL_BASE do tileset)
    for _ in range(700):
        x = rng.randint(0, WIN_W-1)
        y = rng.randint(0, WIN_H-1)
        c = rng.randint(30, 52)
        # tom ligeiramente azulado, como no tileset de interface.py
        pygame.draw.rect(
            bg,
            (c, c+1, c+4),
            (x, y, rng.randint(2,7), rng.randint(2,4))
        )

    # Linhas de pedra subtis — tom cinzento-frio escuro (= WALL_MORTAR do tileset)
    for y in range(0, WIN_H, rng.randint(18, 28)):
        pygame.draw.line(bg, (22, 24, 30), (0, y), (WIN_W, y), 1)

    # Brilhos prateados ocasionais (= SILVER_HI do tileset, muito subtil)
    for _ in range(80):
        x = rng.randint(0, WIN_W-1)
        y = rng.randint(0, WIN_H-1)
        pygame.draw.rect(bg, (55, 60, 68), (x, y, rng.randint(3, 10), 1))

    return bg
