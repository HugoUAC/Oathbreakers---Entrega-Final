import pygame
import threading
import time

import cliente

from cliente.ecra.base import Screen
from cliente.ecra.game_over import GameOverScreen
from cliente.ui.botao import Button
from cliente.ui.mensagem import MessageLog

from cliente.graficos.placeholders import draw_placeholder_tile
from cliente.graficos.animated_sprites import AnimatedSprite, get_sprite_for_class, cmd_to_anim

import cliente.broadcast_receiver as broadcast_receiver

class GameScreen(Screen):
    """Ecrã principal de jogo."""
    def __init__(self, app):
        super().__init__(app)
        self.net         = app.net
        self.map_data    = None
        self.map_w       = 12
        self.players_hud = []
        self.server_msgs = []
        self.alive = True
        self.log         = MessageLog(10)
        self.lock        = threading.Lock()
        self.enemy_popup = False

        # último comando enviado pelo jogador local (para animações)
        self.last_cmd    = ""
        # classe do jogador local (para saber qual sprite animar com last_cmd)
        self.player_class_name = app.player_class["nome"] if app.player_class else "Cavaleiro"

        self.waiting_btn = Button((cliente.PANEL_X+10, 480, cliente.PANEL_W-20, 44), "⚔  Aguardar aliado", font=app.fonts["btn"])
        self.attack_btn  = Button((cliente.PANEL_X+10, 534, cliente.PANEL_W-20, 44), "⚔  Atacar sozinho",  font=app.fonts["btn"])

        self.start_time = time.time()
        self.timer_duration = 120  # 2 minutos em segundos
        self.timer_ended = False

        # Arrancar listener UDP
        listener = broadcast_receiver.BroadcastListener(self.net.udp_sock, self._on_broadcast)
        listener.start()

        # Arrancar loop de sinal TCP
        self.running   = True
        self.tcp_thread = threading.Thread(target=self._tcp_loop, daemon=True)
        self.tcp_thread.start()

        self.log.add("Bem-vindo à Masmorra!", cliente.C_GOLD)

    # ── rede ──────────────────────────────────
    def _on_broadcast(self, data):
        with self.lock:
            try:
                lst = list(data)
                self.map_w       = lst.pop()
                self.map_data    = lst.pop()
                self.server_msgs = lst.pop()
                self.players_hud = lst
            except Exception:
                pass

    def _tcp_loop(self):
        """Recebe sinais do servidor (inimigo encontrado, etc.)."""
        while self.alive:
            try:
                elapsed = time.time() - self.start_time
                if elapsed >= self.timer_duration and not self.timer_ended:
                    self.timer_ended = True
                    self.log.add("⏱ TEMPO ACABOU!", cliente.C_RED)
                    time.sleep(1)
                    self.app.net.send_cmd(cliente.BYE_OP)
                    self.alive = False
                    break

                sig = self.net.recv_signal().strip()
                if sig == cliente.ENEMY:
                    n_fight = self.net.recv_int()
                    with self.lock:
                        self.enemy_popup = True
                        self.n_fight = n_fight
                    self.log.add("⚠ INIMIGO ENCONTRADO!", cliente.C_RED)
                elif sig == cliente.END_OP.strip():
                    self.alive = False
                else:
                    time.sleep(0.1)
            except Exception:
                time.sleep(0.2)
        self.app.switch(GameOverScreen)

    def _send_move(self, cmd):
        if self.enemy_popup:
            return
        try:
            self.net.send_cmd(cmd)
            self.last_cmd = cmd
        except Exception:
            pass

    # ── update ────────────────────────────────
    def update(self, dt):
        """Actualiza animações de todos os sprites com base no último comando."""
        player_name = self.player_class_name

        for class_name in ["Cavaleiro", "Mago", "Arqueiro"]:
            sprite = self.app.sprites.get(class_name)
            if not isinstance(sprite, AnimatedSprite):
                continue

            # Só o sprite do jogador local reage ao last_cmd
            if class_name == player_name:
                anim = cmd_to_anim(self.last_cmd, class_name)

                # attack e heal são one-shot; idle/move fazem loop
                if self.last_cmd in (cliente.ATTACK_OP, cliente.HEAL_OP):
                    if sprite.current_animation != anim:
                        sprite.play_once(anim)
                    # quando a animação one-shot termina, volta a idle
                    if sprite.done:
                        self.last_cmd = ""
                        sprite.set_animation(cmd_to_anim("", class_name))
                else:
                    if sprite.current_animation != anim:
                        sprite.set_animation(anim)

            sprite.update(dt)

        # Actualizar todos os sprites de inimigo (idle loop)
        for enemy_sprite in self.app.sprites.get("enemies", []):
            if isinstance(enemy_sprite, AnimatedSprite):
                enemy_sprite.update(dt)

    # ── eventos ───────────────────────────────
    def handle_event(self, ev):
        # teclado
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if   k == pygame.K_UP    or k == pygame.K_w: self._send_move(cliente.MOVE_UP)
            elif k == pygame.K_DOWN  or k == pygame.K_s: self._send_move(cliente.MOVE_DOWN)
            elif k == pygame.K_LEFT  or k == pygame.K_a: self._send_move(cliente.MOVE_LEFT)
            elif k == pygame.K_RIGHT or k == pygame.K_d: self._send_move(cliente.MOVE_RIGHT)
            elif k == pygame.K_h:                        self._send_move(cliente.HEAL_OP)

        # popup inimigo
        if self.enemy_popup:
            if self.n_fight == 1:
                pygame.time.wait(7000)
                self.enemy_popup = False
            elif self.n_fight == 0:
                if self.waiting_btn.handle_event(ev):
                    self.net.send_wait()
                    with self.lock: self.enemy_popup = False
                    self.log.add("À espera do aliado…", cliente.C_BLUE)
                if self.attack_btn.handle_event(ev):
                    self.net.send_attack()
                    with self.lock: self.enemy_popup = False
                    self.last_cmd = cliente.ATTACK_OP
                    self.log.add("A atacar sozinho!", cliente.C_RED)

        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self._quit()

    def _quit(self):
        self.alive = False
        try: self.net.send_cmd(cliente.BYE_OP)
        except: pass
        self.net.close()
        pygame.quit()

    # ── desenho ───────────────────────────────
    def draw(self, surf):
        surf.fill(cliente.C_STONE)
        self._draw_map(surf)
        self._draw_hud(surf)
        if self.enemy_popup:
            self._draw_enemy_popup(surf)

    def _draw_map(self, surf):
        spr = self.app.sprites
        with self.lock:
            mapa    = self.map_data
            mw      = self.map_w
            players = list(self.players_hud)
        if not mapa:
            return

        # Mapa jogador (letra) -> classe
        player_classes = {}
        alive_players  = set()
        for p in players:
            nome   = p.get("nome", "")
            classe = p.get("classe", "")
            hp     = p.get("vida", 0)
            if nome and hp > 0:
                player_classes[nome[0]] = classe
                alive_players.add(nome[0])

        enemy_list = self.app.sprites.get("enemies", [])

        for row_i, row in enumerate(mapa):
            for col_i, cell in enumerate(row):
                rx   = cliente.MAP_AREA_X + col_i * cliente.TILE
                ry   = cliente.MAP_AREA_Y + row_i * cliente.TILE
                rect = (rx, ry, cliente.TILE, cliente.TILE)

                # chão base
                if spr.get("floor"):
                    surf.blit(spr["floor"], (rx, ry))
                else:
                    draw_placeholder_tile(surf, rect, "floor")

                # elemento
                if cell == '#':
                    if spr.get("wall"):
                        surf.blit(spr["wall"], (rx, ry))
                    else:
                        draw_placeholder_tile(surf, rect, "wall")
                elif cell == '%':
                    if enemy_list:
                        idx = (row_i * 13 + col_i * 7) % len(enemy_list)
                        enemy_sprite = enemy_list[idx]
                        if isinstance(enemy_sprite, AnimatedSprite):
                            surf.blit(enemy_sprite.image, (rx, ry))
                        else:
                            draw_placeholder_tile(surf, rect, "enemy")
                    else:
                        draw_placeholder_tile(surf, rect, "enemy")
                elif cell == '$':
                    if spr.get("chest"):
                        surf.blit(spr["chest"], (rx, ry))
                    else:
                        draw_placeholder_tile(surf, rect, "chest")
                elif cell != '.':
                    # É um jogador
                    if cell in alive_players:
                        classe        = player_classes.get(cell, "Cavaleiro")
                        player_sprite = get_sprite_for_class(classe, self.app.sprites)
                        if isinstance(player_sprite, AnimatedSprite):
                            surf.blit(player_sprite.image, (rx, ry))
                        else:
                            draw_placeholder_tile(surf, rect, "player")

                    # Etiqueta (letra do jogador)
                    t = self.app.fonts["tiny"].render(cell, True, cliente.C_WHITE)
                    surf.blit(t, (rx+2, ry+2))

    def _draw_hud(self, surf):
        f = self.app.fonts
        px, pw = cliente.PANEL_X, cliente.PANEL_W

        pygame.draw.rect(surf, cliente.C_STONE2, (px, 0, pw, cliente.WIN_H))
        pygame.draw.line(surf, cliente.C_GOLD_DIM, (px, 0), (px, cliente.WIN_H), 2)
        t = f["sub"].render("⚔ HERÓIS ⚔", True, cliente.C_GOLD)
        surf.blit(t, (px + pw//2 - t.get_width()//2, 10))

        # Timer
        elapsed   = time.time() - self.start_time
        remaining = max(0, self.timer_duration - elapsed)
        minutes   = int(remaining) // 60
        seconds   = int(remaining) % 60
        timer_color = cliente.C_RED if remaining < 60 else cliente.C_GOLD
        t_timer = f["label"].render(f"⏱ {minutes}:{seconds:02d}", True, timer_color)
        surf.blit(t_timer, (px + pw//2 - t_timer.get_width()//2, 30))

        y = 60
        with self.lock:
            players  = list(self.players_hud)
            srv_msgs = list(self.server_msgs)

        for p in players:
            if not self.alive and p.get("nome") == self.app.player_name:
                continue
            if p.get("vida", 0) <= 0:
                continue
            name   = p.get("nome",   "?")
            cls    = p.get("classe", "?")
            hp     = p.get("vida",   0)
            mp     = p.get("mana",   0)
            status = p.get("status", "?")

            pygame.draw.rect(surf, cliente.C_STONE,    (px+6, y, pw-12, 80), border_radius=6)
            pygame.draw.rect(surf, cliente.C_GOLD_DIM, (px+6, y, pw-12, 80), 1, border_radius=6)
            surf.blit(f["label"].render(f"{name}  [{cls}]", True, cliente.C_PARCHMENT), (px+14, y+6))
            surf.blit(f["small"].render(status, True, cliente.C_GRAY), (px+14, y+24))

            bar_w  = pw - 40
            max_hp = self._class_max(cls, "vida")
            ratio  = max(0, min(1, hp/max_hp)) if max_hp else 0
            pygame.draw.rect(surf, cliente.C_RED_DIM,  (px+14, y+42, bar_w, 10), border_radius=3)
            pygame.draw.rect(surf, cliente.C_HP_GREEN, (px+14, y+42, int(bar_w*ratio), 10), border_radius=3)
            surf.blit(f["tiny"].render(f"HP {hp}/{max_hp}", True, cliente.C_WHITE), (px+14, y+44))

            max_mp = self._class_max(cls, "mana")
            pygame.draw.rect(surf, cliente.C_DARK_GRAY, (px+14, y+56, bar_w, 10), border_radius=3)
            if max_mp:
                ratio_m = max(0, min(1, mp/max_mp))
                pygame.draw.rect(surf, cliente.C_MP_BLUE, (px+14, y+56, int(bar_w*ratio_m), 10), border_radius=3)
            surf.blit(f["tiny"].render(f"MP {mp}/{max_mp}", True, cliente.C_WHITE), (px+14, y+58))
            y += 92

        y2 = max(y+10, 355)
        surf.blit(f["label"].render("Mensagens", True, cliente.C_GOLD_DIM), (px+10, y2))
        y2 += 22
        pygame.draw.rect(surf, cliente.C_STONE,     (px+6, y2, pw-12, len(srv_msgs)*19+8), border_radius=4)
        pygame.draw.rect(surf, cliente.C_DARK_GRAY, (px+6, y2, pw-12, len(srv_msgs)*19+8), 1, border_radius=4)
        for msg in srv_msgs:
            t = f["tiny"].render(str(msg)[:38], True, cliente.C_PARCHMENT)
            surf.blit(t, (px+12, y2+4))
            y2 += 19

        hint = f["tiny"].render("WASD / Setas  |  H=Heal  |  ESC=Sair", True, cliente.C_DARK_PARCH)
        surf.blit(hint, (px+6, cliente.WIN_H-20))

    def _draw_enemy_popup(self, surf):
        f = self.app.fonts
        overlay = pygame.Surface((cliente.WIN_W, cliente.WIN_H), pygame.SRCALPHA)
        overlay.fill((0,0,0,160))
        surf.blit(overlay, (0,0))
        bx, by, bw, bh = cliente.PANEL_X-180, cliente.WIN_H//2-140, cliente.PANEL_W+160, 280
        pygame.draw.rect(surf, cliente.C_STONE2, (bx, by, bw, bh), border_radius=10)
        pygame.draw.rect(surf, cliente.C_RED,    (bx, by, bw, bh), 3, border_radius=10)
        t = f["sub"].render("⚠ INIMIGO ENCONTRADO! ⚠", True, cliente.C_RED)
        surf.blit(t, (bx+bw//2-t.get_width()//2, by+20))
        t2 = f["small"].render("O que pretendes fazer?", True, cliente.C_PARCHMENT)
        surf.blit(t2, (bx+bw//2-t2.get_width()//2, by+60))
        pw = cliente.PANEL_W + 140
        self.waiting_btn.rect = pygame.Rect(bx+20, by+100, pw-40, 52)
        self.attack_btn.rect  = pygame.Rect(bx+20, by+164, pw-40, 52)
        self.waiting_btn.draw(surf)
        self.attack_btn.draw(surf)

    def _class_max(self, cls_name, attr):
        if not self.app.player_class:
            return 100
        if self.app.player_class.get("nome") == cls_name:
            return self.app.player_class.get(attr, 100)
        return 100
