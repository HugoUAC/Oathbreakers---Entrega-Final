import pygame
import json
import os

from cliente import *

# Mapa de classe para sprite
CHARACTER_SPRITES = {
    "Cavaleiro": "Soldier",
    "Mago": "Monk",
    "Arqueiro": "Archer",
}

CLASS_ANIMATIONS = {
    "Cavaleiro": {
        "idle":   "Idle",
        "move":   "Run",
        "attack": "Attack 1",
        "heal":   "Guard",
    },
    "Mago": {
        "idle":   "Idle",
        "move":   "Run",
        "attack": "Heal",
        "heal":   "Heal Effect",
    },
    "Arqueiro": {
        "idle":   "Idle",
        "move":   "Run",
        "attack": "Shoot",
        "heal":   "Arrow",
    }
}

ENEMY_SPRITES = [
    ("Barrel_Yellow", "Idle_In"),
    ("TNT_Red",       "Idle"),
    ("Torch_Purple",  "Idle"),
]

SPRITE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sprites", "Classes")

MONSTER_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sprites", "Monstros")


class AnimatedSprite:
    """
    Carrega um spritesheet exportado pelo Aseprite (PNG + JSON)
    e fornece animações por nome de tag.
    """
    def __init__(self, png_path: str, json_path: str, scale: tuple = None):
        self.scale        = scale
        self._timer       = 0.0
        self._frame_index = 0
        self._loop        = True
        self.done         = False

        sheet = pygame.image.load(png_path).convert_alpha()

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        frames_raw = data["frames"]
        if isinstance(frames_raw, dict):
            frames_raw = list(frames_raw.values())

        self._frames = []
        for fr in frames_raw:
            r    = fr["frame"]
            surf = sheet.subsurface(pygame.Rect(r["x"], r["y"], r["w"], r["h"]))
            if scale:
                surf = pygame.transform.scale(surf, scale)
            self._frames.append((surf, fr["duration"] / 1000.0))

        self.animations: dict[str, tuple[int, int]] = {}
        try:
            for tag in data["meta"]["frameTags"]:
                self.animations[tag["name"]] = (tag["from"], tag["to"])
        except KeyError:
            pass

        self._anim_from   = 0
        self._anim_to     = len(self._frames) - 1
        self._frame_index = 0

        if self.animations:
            self.set_animation(next(iter(self.animations)))

        self.image: pygame.Surface = self._frames[self._frame_index][0]

    def set_animation(self, name: str, loop: bool = True, restart: bool = False):
        if name not in self.animations:
            return
        fr, to = self.animations[name]
        if not restart and (self._anim_from, self._anim_to) == (fr, to):
            return
        self._anim_from   = fr
        self._anim_to     = to
        self._frame_index = fr
        self._timer       = 0.0
        self._loop        = loop
        self.done         = False
        self.image        = self._frames[self._frame_index][0]

    def play_once(self, name: str):
        self.set_animation(name, loop=False, restart=True)

    def update(self, dt: float):
        if self.done:
            return
        _, duration = self._frames[self._frame_index]
        self._timer += dt
        if self._timer >= duration:
            self._timer -= duration
            self._frame_index += 1
            if self._frame_index > self._anim_to:
                if self._loop:
                    self._frame_index = self._anim_from
                else:
                    self._frame_index = self._anim_to
                    self.done = True
        self.image = self._frames[self._frame_index][0]

    def available_animations(self) -> list:
        return list(self.animations.keys())

    @property
    def current_animation(self) -> str:
        for name, (fr, to) in self.animations.items():
            if fr <= self._frame_index <= to:
                return name
        return ""


def load_sprites():
    """Carrega todos os sprites: classes, inimigos, tilesets"""
    scale = (TILE, TILE)
    sprites = {}
    
    # Carregar sprites de classe
    for class_name, sprite_name in CHARACTER_SPRITES.items():
        png = os.path.join(SPRITE_DIR, f"{sprite_name}_sheet.png")
        jsn = os.path.join(SPRITE_DIR, f"{sprite_name}_sheet.json")
        print(f"[sprites] loading {sprite_name}")
        if os.path.exists(png) and os.path.exists(jsn):
            try:
                sprites[class_name] = AnimatedSprite(png, jsn, scale=scale)
                print(f"[sprites] {sprite_name} OK")
            except Exception as e:
                print(f"[sprites] erro {sprite_name}: {e}")
                sprites[class_name] = None
        else:
            print(f"[sprites] ficheiros não encontrados: {sprite_name}")
            sprites[class_name] = None

    # Carregar os 3 sprites de inimigo da pasta Monstros
    enemy_list = []
    for base_name, idle_anim in ENEMY_SPRITES:
        png = os.path.join(MONSTER_DIR, f"{base_name}_sheet.png")
        jsn = os.path.join(MONSTER_DIR, f"{base_name}_sheet.json")
        print(f"[sprites] loading enemy {base_name}")
        if os.path.exists(png) and os.path.exists(jsn):
            try:
                spr = AnimatedSprite(png, jsn, scale=scale)
                # definir animação idle imediatamente
                if idle_anim in spr.animations:
                    spr.set_animation(idle_anim)
                elif spr.animations:
                    spr.set_animation(next(iter(spr.animations)))
                enemy_list.append(spr)
                print(f"[sprites] enemy {base_name} OK — anims: {spr.available_animations()}")
            except Exception as e:
                print(f"[sprites] erro enemy {base_name}: {e}")
                enemy_list.append(None)
        else:
            print(f"[sprites] enemy ficheiros não encontrados: {base_name}")
            enemy_list.append(None)
    
    sprites["enemies"] = enemy_list

    return sprites


def get_sprite_for_class(class_name: str, sprites: dict) -> AnimatedSprite:
    """Retorna o sprite animado para uma classe específica"""
    return sprites.get(class_name)


def cmd_to_anim(cmd: str, class_name: str) -> str:
    """Converte um comando em nome de animação"""
    anims = CLASS_ANIMATIONS.get(class_name)
    if not anims:
        return "Idle"
    if cmd in (MOVE_UP, MOVE_DOWN, MOVE_LEFT, MOVE_RIGHT):
        return anims["move"]
    if cmd == ATTACK_OP:
        return anims["attack"]
    if cmd == HEAL_OP:
        return anims["heal"]
    return anims["idle"]
