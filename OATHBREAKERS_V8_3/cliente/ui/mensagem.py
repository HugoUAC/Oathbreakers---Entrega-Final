import cliente
import pygame

class MessageLog:
    def __init__(self, max_lines=8):
        self.lines    = []
        self.max_lines = max_lines

    def add(self, msg, color=cliente.C_PARCHMENT):
        self.lines.append((msg, color))
        if len(self.lines) > self.max_lines:
            self.lines.pop(0)

    def draw(self, surf, x, y, w, font):
        pygame.draw.rect(surf, cliente.C_STONE, (x, y, w, self.max_lines*20+10), border_radius=4)
        pygame.draw.rect(surf, cliente.C_GOLD_DIM, (x, y, w, self.max_lines*20+10), 1, border_radius=4)
        for i, (line, col) in enumerate(self.lines):
            t = font.render(line[:55], True, col)
            surf.blit(t, (x+6, y+5+i*20))
