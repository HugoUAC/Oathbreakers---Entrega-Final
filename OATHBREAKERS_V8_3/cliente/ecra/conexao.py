import cliente
from cliente.ecra.base import Screen
from cliente.ecra.classe import ClassScreen
from cliente.ui.botao import Button
from cliente.ui.caixa_input import InputBox
from cliente.rede import NetworkClient
from cliente import *
import pygame

class ConnectScreen(Screen):
    """Ecrã inicial: inserir IP e nome."""
    def __init__(self, app):
        super().__init__(app)
        f = app.fonts
        cx = cliente.WIN_W // 2
        self.ip_box   = InputBox((cx-200, 300, 400, 38), "Endereço IP do servidor", f["input"])
        self.name_box = InputBox((cx-200, 380, 400, 38), "Nome do jogador (máx 10)", f["input"])
        self.btn_conn = Button((cx-100, 450, 200, 44), "⚔  Entrar", font=f["btn"])
        self.error    = ""
    
    def _blit_center(self,surf, img, y):
        surf.blit(img, (WIN_W//2 - img.get_width()//2, y))

    def handle_event(self, ev):
        self.ip_box.handle_event(ev)
        self.name_box.handle_event(ev)
        if self.btn_conn.handle_event(ev) or (
            ev.type == pygame.KEYDOWN and ev.key == pygame.K_RETURN
        ):
            self._connect()

    def _connect(self):
        ip   = self.ip_box.text.strip()
        name = self.name_box.text.strip()
        if not ip or not name:
            self.error = "Preenche o IP e o nome!"; return
        try:
            net = NetworkClient(ip)
            self.app.net = net
            self.app.player_name = name
            self.app.switch(ClassScreen)
        except Exception as e:
            self.error = f"Erro: {e}"

    def draw(self, surf):
        self.app.draw_bg(surf)
        f = self.app.fonts
        self._blit_center(surf, f["title"].render("⚔  OATHBREAKERS  ⚔", True, cliente.C_GOLD), cliente.WIN_H//5)
        self._blit_center(surf, f["sub"].render("A Masmorra Aguarda…", True, cliente.C_PARCHMENT), cliente.WIN_H//5+54)
        # separador
        pygame.draw.line(surf, cliente.C_GOLD_DIM, (cliente.WIN_W//2-220, 270), (cliente.WIN_W//2+220, 270), 1)
        pygame.draw.line(surf, cliente.C_BLUE,     (cliente.WIN_W//2-120, 272), (cliente.WIN_W//2+120, 272), 1)
        self._blit_center(surf, f["label"].render("Servidor", True, cliente.C_GOLD), 280)
        self.ip_box.draw(surf)
        self._blit_center(surf, f["label"].render("Jogador", True, cliente.C_GOLD), 360)
        self.name_box.draw(surf)
        self.btn_conn.draw(surf)
        if self.error:
            t = f["small"].render(self.error, True, cliente.C_RED)
            surf.blit(t, t.get_rect(centerx=cliente.WIN_W//2, y=510))