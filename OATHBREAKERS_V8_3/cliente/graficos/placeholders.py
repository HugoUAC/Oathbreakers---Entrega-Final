import pygame
import cliente


def draw_placeholder_tile(surf, rect, key):
    """Fallback visual quando não há sprite PNG."""
    x, y, w, h = rect
    if key == "floor":
        pygame.draw.rect(surf, cliente.C_FLOOR, rect)
        # linhas de pedra
        for i in range(0, h, h//2):
            pygame.draw.line(surf, cliente.C_STONE2, (x, y+i), (x+w, y+i), 1)
        for i in range(0, w, w//2):
            pygame.draw.line(surf, cliente.C_STONE2, (x+i, y), (x+i, y+h), 1)
    elif key == "wall":
        pygame.draw.rect(surf, cliente.C_WALL, rect)
        pygame.draw.rect(surf, cliente.C_STONE2, rect, 1)
        # tijolo
        pygame.draw.line(surf, cliente.C_STONE2, (x, y+h//2), (x+w, y+h//2), 1)
        pygame.draw.line(surf, cliente.C_STONE2, (x+w//2, y), (x+w//2, y+h//2), 1)
    elif key == "player":
        pygame.draw.rect(surf, cliente.C_FLOOR, rect)
        # figura simples do cavaleiro
        cx, cy = x+w//2, y+h//2
        pygame.draw.circle(surf, cliente.C_PLAYER_BLU, (cx, cy-8), 8)
        pygame.draw.rect(surf, cliente.C_PLAYER_BLU, (cx-7, cy, 14, 16))
        pygame.draw.polygon(surf, cliente.C_GOLD, [(cx-10, cy+4),(cx-7,cy),(cx-7,cy+16),(cx-10,cy+12)])
    elif key == "player2":
        pygame.draw.rect(surf, cliente.C_FLOOR, rect)
        cx, cy = x+w//2, y+h//2
        pygame.draw.circle(surf, cliente.C_GOLD, (cx, cy-8), 8)
        pygame.draw.rect(surf, cliente.C_GOLD_DIM, (cx-7, cy, 14, 16))
    elif key == "enemy":
        pygame.draw.rect(surf, cliente.C_FLOOR, rect)
        cx, cy = x+w//2, y+h//2
        # caveira
        pygame.draw.circle(surf, cliente.C_GRAY, (cx, cy-6), 9)
        pygame.draw.rect(surf, cliente.C_GRAY, (cx-6, cy+3, 12, 8))
        pygame.draw.circle(surf, cliente.C_STONE, (cx-3, cy-7), 3)
        pygame.draw.circle(surf, cliente.C_STONE, (cx+3, cy-7), 3)
    elif key == "chest":
        pygame.draw.rect(surf, cliente.C_FLOOR, rect)
        cx, cy = x+w//2, y+h//2
        pygame.draw.rect(surf, cliente.C_GOLD_DIM, (cx-10, cy-5, 20, 14), border_radius=2)
        pygame.draw.rect(surf, cliente.C_GOLD,     (cx-10, cy-5, 20,  6), border_radius=2)
        pygame.draw.circle(surf, cliente.C_GOLD,   (cx, cy+2), 3)
    else:
        pygame.draw.rect(surf, cliente.C_STONE2, rect)