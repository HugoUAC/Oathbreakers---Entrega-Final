import pygame

from cliente.ecra.base import Screen
from cliente.ui.botao import Button
from cliente import *


class GameOverScreen(Screen):

    def __init__(self, app):
        self.game_over = False
        super().__init__(app)

        f = app.fonts
        cx = WIN_W // 2

        self.title = "TU MORRESTE!"
        self.subtitle = "O inimigo foi forte demais..."

        self.btn_restart = Button(
            (cx - 150, 350, 300, 60),
            "⚔ Recomeçar",
            font=f["btn"]
        )

        self.btn_exit = Button(
            (cx - 150, 430, 300, 60),
            "🚪 Sair do jogo",
            font=f["btn"]
        )

    def handle_event(self, ev):

        if self.btn_restart.handle_event(ev):
            # volta ao início (ConnectScreen)
            from cliente.ecra.conexao import ConnectScreen
            self.app.switch(ConnectScreen)

            # opcional: reset estado
            self.app.net = None
            self.app.player_class = None
            self.app.player_name = ""

        if self.btn_exit.handle_event(ev):
            import sys
            pygame.quit()
            sys.exit()

    def update(self, dt=0):
        pass

    def draw(self, surf):

        self.app.draw_bg(surf)

        f = self.app.fonts

        title = f["title"].render(self.title, True, C_RED)
        sub = f["sub"].render(self.subtitle, True, C_PARCHMENT)

        surf.blit(title, (WIN_W//2 - title.get_width()//2, 150))
        surf.blit(sub, (WIN_W//2 - sub.get_width()//2, 230))

        self.btn_restart.draw(surf)
        self.btn_exit.draw(surf)