import pygame
import sys
import time

from cliente import *

from cliente.graficos.animated_sprites import load_sprites
from cliente.graficos.background import make_bg

from cliente.ecra.conexao import ConnectScreen

class App:
    def __init__(self):
        pygame.init()


        pygame.display.set_caption("⚔ OATHBREAKERS")

        self.screen = pygame.display.set_mode(
            (WIN_W, WIN_H)
        )

        self.clock = pygame.time.Clock()

        mono = pygame.font.match_font(
            "dejavusansmono,couriernew,monospace"
        )

        deco = pygame.font.match_font(
            "palatino,georgia,serif"
        )

        self.fonts = {
            "title": pygame.font.Font(deco, 52),
            "sub": pygame.font.Font(deco, 28),
            "btn": pygame.font.Font(mono, 18),
            "label": pygame.font.Font(mono, 16),
            "small": pygame.font.Font(mono, 13),
            "tiny": pygame.font.Font(mono, 11),
            "input": pygame.font.Font(mono, 17),
        }

        self.sprites = load_sprites()

        self._bg = make_bg()

        self.net = None
        self.player_name = ""
        self.player_class = None

        self.current = ConnectScreen(self)

    def draw_bg(self, surf):
        surf.blit(self._bg, (0,0))

    def switch(self, cls):
        self.current = cls(self)

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000.0
            for ev in pygame.event.get():

                if ev.type == pygame.QUIT:

                    if self.net:
                        self.net.close()

                    pygame.quit()
                    sys.exit()

                self.current.handle_event(ev)

            self.current.update(dt)

            self.current.draw(self.screen)

            pygame.display.flip()