PORT          = 35000
COMMAND_SIZE  = 10
INT_SIZE      = 8

MOVE_UP    = "move_up   "
MOVE_DOWN  = "move_down "
MOVE_LEFT  = "move_left "
MOVE_RIGHT = "move_right"
HEAL_OP    = "heal      "
WAIT_OP    = "wait      "
ATTACK_OP  = "attack    "
BYE_OP     = "bye      "
END_OP     = "stop      "
ENEMY      = '%'

# ─────────────────────────────────────────────
#  PALETA PRATEADA COM DESTAQUES AZUIS
#  Inspirada no tileset pygame.draw de interface.py
#  Wall: blocos cinzento-frio com highlight prateado
#  Floor: lajes cinzentas frias com brilho azulado
# ─────────────────────────────────────────────
C_BLACK      = (0,    0,    0  )
C_STONE      = (28,   30,   34 )   # fundo geral — cinzento escuro frio (= WALL_BASE do tileset)
C_STONE2     = (42,   45,   52 )   # painel / superfícies secundárias (= entre WALL_BASE e FLOOR_MORTAR)
C_GOLD       = (148,  158,  172)   # PRATEADO — títulos, bordas principais (= SILVER_HI do tileset)
C_GOLD_DIM   = (85,   95,   110)   # prateado dim — bordas secundárias (= WALL_LIGHT escurecido)
C_RED        = (180,  50,   55 )   # vermelho — perigo, inimigos
C_RED_DIM    = (90,   25,   30 )   # vermelho escuro — barra HP vazia
C_BLUE       = (70,   120,  200)   # azul — destaque primário (barra MP, links)
C_BLUE_ACC   = (80,   140,  220)   # azul vivo — bordas activas / hover (= C_BLUE_ACC do interface)
C_GREEN      = (60,   180,  90 )   # verde — barra HP
C_PARCHMENT  = (200,  215,  235)   # texto principal — branco azulado frio
C_DARK_PARCH = (120,  135,  155)   # texto secundário — cinza azulado
C_TORCH      = (255,  160,  60 )   # laranja tocha (guardado para efeitos especiais)
C_WHITE      = (230,  240,  255)   # branco frio
C_GRAY       = (100,  110,  125)   # cinza médio
C_DARK_GRAY  = (38,   42,   50 )   # cinza escuro (= FLOOR_MORTAR do tileset)
C_ENEMY_RED  = (200,  55,   55 )   # vermelho inimigo
C_WALL       = (22,   24,   28 )   # tile de parede mais escuro (= WALL_MORTAR)
C_FLOOR      = (40,   44,   50 )   # tile de chão base (= FLOOR_COLORS médio)
C_PLAYER_BLU = (70,   130,  210)   # destaque jogador — azul médio
C_CHEST_YEL  = (148,  158,  172)   # baú — prateado (mesmo que C_GOLD)
C_HP_GREEN   = (60,   200,  80 )   # barra HP
C_MP_BLUE    = (70,   120,  220)   # barra MP — azul vivo
C_BTN_HOVER  = (55,   70,   95 )   # hover botão — azulado escuro
C_BTN_PRESS  = (35,   45,   65 )   # pressed botão — azul muito escuro
C_OVERLAY    = (0,    0,    0,  180)

# ─────────────────────────────────────────────
#  TAMANHOS
# ─────────────────────────────────────────────
WIN_W, WIN_H = 1100, 760
TILE         = 52          # pixels por célula do mapa
MAP_AREA_X   = 10
MAP_AREA_Y   = 10
PANEL_X      = MAP_AREA_X + TILE * 12 + 10   # painel direito
PANEL_W      = WIN_W - PANEL_X - 10
