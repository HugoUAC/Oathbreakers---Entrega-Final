from cliente.ecra.base import Screen
from cliente.ecra.jogo import GameScreen
from cliente.ui.botao import Button
from cliente.graficos.animated_sprites import AnimatedSprite, CHARACTER_SPRITES, CLASS_ANIMATIONS, SPRITE_DIR
import cliente
import pygame
import os

PREVIEW_SIZE = (96, 96)

def _load_preview_sprite(class_name: str):
    sprite_name = CHARACTER_SPRITES.get(class_name)
    if not sprite_name:
        return None
    png = os.path.join(SPRITE_DIR, f"{sprite_name}_sheet.png")
    jsn = os.path.join(SPRITE_DIR, f"{sprite_name}_sheet.json")
    if not (os.path.exists(png) and os.path.exists(jsn)):
        return None
    try:
        spr = AnimatedSprite(png, jsn, scale=PREVIEW_SIZE)
        anims = CLASS_ANIMATIONS.get(class_name, {})
        idle_anim = anims.get("idle", "Idle")
        if idle_anim in spr.animations:
            spr.set_animation(idle_anim)
        elif spr.animations:
            spr.set_animation(next(iter(spr.animations)))
        return spr
    except Exception as e:
        print(f"[classe.py] erro ao carregar sprite de {class_name}: {e}")
        return None


class ClassScreen(Screen):
    """Escolha de classe com prévia de sprites animados."""

    # ── dimensões fixas ───────────────────────────────────────
    SPR_W   = 96
    SPR_H   = 96
    BTN_W   = 400
    BTN_H   = 64
    GAP     = 20   # espaço horizontal entre moldura do sprite e botão
    ROW_PAD = 28   # espaço vertical entre linhas

    def __init__(self, app):
        super().__init__(app)
        net = app.net
        net.send_name(app.player_name)
        self.classes = net.recv_classes()
        self.selected = None
        self.btns     = []
        self.rows     = []   # info de layout por classe
        f = app.fonts

        n        = len(self.classes)
        # altura de cada linha: moldura sprite (SPR_H+8) + label em baixo + stats
        row_h    = self.SPR_H + 8 + 14 + 16   # moldura + nome_cls + stats
        total_h  = n * row_h + (n - 1) * self.ROW_PAD
        start_y  = (cliente.WIN_H - total_h) // 2 + 20   # centrado verticalmente

        # bloco central: sprite_moldura | gap | botão
        block_w  = (self.SPR_W + 8) + self.GAP + self.BTN_W
        block_x  = (cliente.WIN_W - block_w) // 2   # X esquerdo do bloco

        spr_x    = block_x                           # X da moldura
        btn_x    = block_x + (self.SPR_W + 8) + self.GAP  # X do botão

        for i, cls in enumerate(self.classes):
            row_y    = start_y + i * (row_h + self.ROW_PAD)
            frame_y  = row_y                              # topo da moldura
            spr_inner_y = frame_y + 4                    # interior da moldura

            # botão centrado verticalmente com a moldura
            btn_y    = frame_y + ((self.SPR_H + 8) - self.BTN_H) // 2

            self.btns.append(
                Button((btn_x, btn_y, self.BTN_W, self.BTN_H),
                       f"{cls['nome']}  —  {cls['descricao']}",
                       font=f["small"])
            )

            stats = (f"HP:{cls['vida']}   MP:{cls.get('mana', 0)}"
                     f"   ATK:{cls['ataque']}   DEF:{cls['defesa']}")

            self.rows.append({
                "sprite":    _load_preview_sprite(cls["nome"]),
                "spr_x":     spr_x + 4,          # interior X
                "spr_y":     spr_inner_y,         # interior Y
                "frame_x":   spr_x,
                "frame_y":   frame_y,
                "nome":      cls["nome"],
                "nome_y":    frame_y + self.SPR_H + 8 + 2,   # abaixo da moldura
                "nome_cx":   spr_x + (self.SPR_W + 8) // 2,  # centro X
                "stats":     stats,
                "stats_x":   btn_x,
                "stats_y":   btn_y + self.BTN_H + 4,
            })

    # ─────────────────────────────────────────────────────────

    def _blit_center(self, surf, img, y):
        surf.blit(img, (cliente.WIN_W // 2 - img.get_width() // 2, y))

    def handle_event(self, ev):
        for i, btn in enumerate(self.btns):
            if btn.handle_event(ev):
                self.selected = i
                cls = self.classes[i]
                self.app.net.send_class(cls)
                self.app.player_class = cls
                self.app.switch(GameScreen)

    def update(self, dt):
        for row in self.rows:
            if row["sprite"]:
                row["sprite"].update(dt)

    def draw(self, surf):
        self.app.draw_bg(surf)
        f  = self.app.fonts
        cx = cliente.WIN_W // 2

        # ── Título ──────────────────────────────────────────
        self._blit_center(
            surf,
            f["title"].render("Escolhe a tua Classe", True, cliente.C_GOLD),
            40
        )
        pygame.draw.line(surf, cliente.C_GOLD,     (cx - 240, 105), (cx + 240, 105), 1)
        pygame.draw.line(surf, cliente.C_BLUE,     (cx - 130, 108), (cx + 130, 108), 1)

        # ── Linhas ──────────────────────────────────────────
        for btn, row in zip(self.btns, self.rows):

            # Moldura do sprite
            frame_rect = pygame.Rect(row["frame_x"], row["frame_y"],
                                     self.SPR_W + 8, self.SPR_H + 8)
            pygame.draw.rect(surf, cliente.C_STONE2,   frame_rect, border_radius=6)
            pygame.draw.rect(surf, cliente.C_GOLD_DIM, frame_rect, 1, border_radius=6)

            # Sprite animado (ou fallback)
            spr = row["sprite"]
            if spr:
                surf.blit(spr.image, (row["spr_x"], row["spr_y"]))
            else:
                cx_fb = row["spr_x"] + self.SPR_W // 2
                cy_fb = row["spr_y"] + self.SPR_H // 2
                pygame.draw.circle(surf, cliente.C_BLUE,
                                   (cx_fb, cy_fb), self.SPR_W // 2 - 4)
                ini = f["sub"].render(row["nome"][0], True, cliente.C_WHITE)
                surf.blit(ini, (cx_fb - ini.get_width() // 2,
                                cy_fb - ini.get_height() // 2))

            # Nome da classe centrado sob a moldura
            nome_surf = f["tiny"].render(row["nome"], True, cliente.C_GOLD)
            surf.blit(nome_surf,
                      (row["nome_cx"] - nome_surf.get_width() // 2, row["nome_y"]))

            # Botão
            btn.draw(surf)

            # Stats à direita, abaixo do botão
            stats_surf = f["small"].render(row["stats"], True, cliente.C_GOLD_DIM)
            surf.blit(stats_surf, (row["stats_x"], row["stats_y"]))