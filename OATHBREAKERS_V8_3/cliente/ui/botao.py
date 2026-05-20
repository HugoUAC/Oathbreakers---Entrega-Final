import pygame
from cliente import *

class Button:
    def __init__(self, rect, label, font=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font

        self.hovered = False
        self.pressed = False

    def handle_event(self, ev):
        if ev.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(ev.pos)

        if ev.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(ev.pos):
                self.pressed = True
                return True

        if ev.type == pygame.MOUSEBUTTONUP:
            self.pressed = False

        return False

    def draw(self, surf):
        col = C_BTN_PRESS if self.pressed else (
            C_BTN_HOVER if self.hovered else C_STONE2
        )

        pygame.draw.rect(surf, col, self.rect, border_radius=6)

        pygame.draw.rect(
            surf,
            C_GOLD_DIM,
            self.rect,
            2,
            border_radius=6
        )

        if self.font:
            txt = self.font.render(
                self.label,
                True,
                C_PARCHMENT
            )

            surf.blit(
                txt,
                txt.get_rect(center=self.rect.center)
            )