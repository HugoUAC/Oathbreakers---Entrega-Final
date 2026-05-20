import pygame
import cliente

class InputBox:
    def __init__(self, rect, placeholder="", font=None):
        self.rect   = pygame.Rect(rect)
        self.text   = ""
        self.placeholder = placeholder
        self.font   = font
        self.active = False

    def handle_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(ev.pos)
        if ev.type == pygame.KEYDOWN and self.active:
            if ev.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif ev.key == pygame.K_RETURN:
                return self.text
            else:
                self.text += ev.unicode
        return None

    def draw(self, surf):
        # activo: destaque azul vivo; inactivo: borda prateada dim
        border = cliente.C_BLUE_ACC if self.active else cliente.C_GOLD_DIM
        pygame.draw.rect(surf, cliente.C_STONE, self.rect, border_radius=4)
        pygame.draw.rect(surf, border, self.rect, 2, border_radius=4)
        display = self.text if self.text else self.placeholder
        col     = cliente.C_PARCHMENT if self.text else cliente.C_DARK_PARCH
        if self.font:
            t = self.font.render(display, True, col)
            surf.blit(t, (self.rect.x+8, self.rect.y+6))
