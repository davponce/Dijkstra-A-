"""
╔══════════════════════════════════════════════════════════════════════════════╗
║   ⚔  MAZMORRA — Visualizador de Algoritmos de Búsqueda y Optimización  ⚔   ║
║   Etapa 1 · BFS | DFS | Profundidad Limitada | Profundidad Iterativa        ║
║   Etapa 2 · Voraz (Greedy) | A* con terrenos ponderados                     ║
║   Etapa 3 · Prim | Kruskal (Árbol de Expansión Mínima)                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

Controles:
  • Panel derecho: elige la Etapa (1 / 2 / 3), el algoritmo y las opciones
  • ▶ INICIAR        → lanza la animación paso a paso
  • Limpiar colores  → borra la visualización sin modificar el mapa
  • ↺ Reset mapa     → restaura el mapa original de la mazmorra

Etapa 1 — edición:
  • Modo Muros  : clic izq. coloca muro | clic der. lo elimina (arrastrar OK)
  • Modo Inicio / Meta: clic cambia el nodo de partida o destino

Etapa 2 — edición:
  • Igual que E1 + Modo Terreno: pinta celdas con Suelo / Hierba / Lodo
  • Los terrenos tienen costo diferente (suelo=1, hierba=3, lodo=5)
  • Comparación: BFS elige camino con menos nodos; A* elige camino más barato

Etapa 3 — edición:
  • + Nodo   : clic izq. coloca un waypoint | clic der. lo elimina
  • − Nodo   : clic izq. elimina el waypoint más cercano
  • Requiere al menos 2 nodos para ejecutar el MST
  • El nodo 0 (verde) es la raíz de Prim
"""

import pygame
import collections
import heapq
import sys
import math

# ═══════════════════════════════════════════════════════════════════════════════
#  COLORES
# ═══════════════════════════════════════════════════════════════════════════════
C_SUELO      = (240, 232, 198)
C_MURO       = ( 38,  26,  12)
C_INICIO     = ( 50, 215,  70)
C_META       = (225,  40,  40)
C_CAMINO     = (255, 215,   0)

# Etapa 1 — exploración
C_BFS_VIS    = ( 85, 148, 255);  C_BFS_FRONT  = ( 12,  62, 205)
C_DFS_VIS    = (255, 170,  65);  C_DFS_FRONT  = (195,  90,   0)
C_LIM_VIS    = (195, 118, 255);  C_LIM_FRONT  = (118,  18, 215)
C_IDA_VIS    = ( 65, 225, 205);  C_IDA_FRONT  = (  0, 148, 132)

# Etapa 2 — exploración
C_GRD_VIS    = ( 64, 220, 220);  C_GRD_FRONT  = (  0, 158, 158)
C_AST_VIS    = (255, 140,  50);  C_AST_FRONT  = (200,  80,   0)

# Etapa 2 — terrenos
C_HIERBA     = ( 90, 170,  70)
C_LODO       = (130,  95,  45)

# Etapa 3 — MST
C_NODO_MST   = (255, 220,  50)
C_NODO_RAIZ  = ( 50, 230, 120)
C_ARISTA_ADD = ( 50, 220, 100)
C_PRIM_CONS  = (255, 200,  40)
C_KRUS_CONS  = (255, 100, 150)

# UI
C_FONDO      = ( 20,  16,  10)
C_PANEL      = ( 30,  25,  18)
C_PBORDE     = ( 78,  66,  46)
C_BTN        = ( 55,  48,  33)
C_BTN_HOV    = ( 78,  68,  47)
C_BTN_ACT    = ( 92,  75,  22)
C_BTN_OK     = ( 28, 112,  55);  C_BTN_OK2  = ( 22,  85,  42)
C_BTN_ERR    = (115,  35,  28)
C_BTN_E1     = ( 30,  60, 110);  C_BTN_E1A  = ( 50,  90, 165)
C_BTN_E2     = ( 80,  50,  10);  C_BTN_E2A  = (130,  80,  18)
C_BTN_E3     = ( 60,  20,  80);  C_BTN_E3A  = ( 95,  35, 128)
C_TEXTO      = (225, 215, 172)
C_TITULO     = (255, 195,  42)
C_SUB        = (168, 152, 110)
C_SEP        = ( 78,  68,  48)

# ═══════════════════════════════════════════════════════════════════════════════
#  CUADRÍCULA
# ═══════════════════════════════════════════════════════════════════════════════
COLS, FILAS = 25, 25

# ═══════════════════════════════════════════════════════════════════════════════
#  LAYOUT  (calculado en init_layout tras pygame.init)
# ═══════════════════════════════════════════════════════════════════════════════
TAM = GRID_W = PANEL_W = STATUS_H = ALTO = ANCHO = 0
SC      = 1.0
F_SM    = F_MD = F_LG = None
TAM_BASE = 32


def _font(size, bold=False):
    for name in ("Consolas", "Courier New", "monospace"):
        try:
            f = pygame.font.SysFont(name, max(8, size), bold=bold)
            if f:
                return f
        except Exception:
            pass
    return pygame.font.SysFont(None, max(8, size) + 2)


def s(val):
    """Escala un valor entero por SC."""
    return max(1, int(val * SC))


def init_layout():
    global TAM, GRID_W, PANEL_W, STATUS_H, ALTO, ANCHO, SC
    global F_SM, F_MD, F_LG

    info       = pygame.display.Info()
    sw, sh     = info.current_w, info.current_h
    usable_h   = sh - 90
    usable_w   = sw - 40
    STATUS_H   = max(36, usable_h // 18)
    TAM        = (usable_h - STATUS_H) // FILAS
    TAM        = max(16, min(TAM, 80))
    GRID_W     = COLS * TAM
    ALTO       = GRID_W + STATUS_H
    PANEL_W    = max(240, min(usable_w - GRID_W, 460))
    ANCHO      = GRID_W + PANEL_W
    SC         = TAM / TAM_BASE
    F_SM       = _font(int(11 * SC))
    F_MD       = _font(int(13 * SC), bold=True)
    F_LG       = _font(int(17 * SC), bold=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  MAPA DE MAZMORRA
# ═══════════════════════════════════════════════════════════════════════════════
MAPA_BASE = [
    "1111111111111111111111111",
    "1000010000100000010000001",
    "1010110101010111010111101",
    "1010000001000010000100001",
    "1011101101110111110111111",
    "1000100010000000000001001",
    "1110111010111111111010101",
    "1000001000000000001010001",
    "1011101110111011101011101",
    "1000100000100010000001001",
    "1110101111101110111101001",
    "1000000000000000000000001",
    "1011111010111010101111101",
    "1000001010100010100001001",
    "1110101010101111110101111",
    "1000100000000000001000001",
    "1011111110111011111011101",
    "1000000010100000001000001",
    "1110111010101111101110101",
    "1000001000100000000001001",
    "1011101111101011101111101",
    "1000100001000000100000001",
    "1110101101111010101110101",
    "1000000000000000000000001",
    "1111111111111111111111111",
]


def construir_muros(mapa=MAPA_BASE):
    return {(r, c)
            for r, fila in enumerate(mapa)
            for c, ch in enumerate(fila) if ch == "1"}


# ═══════════════════════════════════════════════════════════════════════════════
#  NAVEGACIÓN
# ═══════════════════════════════════════════════════════════════════════════════
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def get_vecinos(pos, muros):
    r, c = pos
    return [(r + dr, c + dc) for dr, dc in DIRS
            if 0 <= r + dr < FILAS and 0 <= c + dc < COLS
            and (r + dr, c + dc) not in muros]


def reconstruir_camino(padre, fin):
    cam, n = [], fin
    while n is not None:
        cam.append(n)
        n = padre.get(n)
    return cam  # [fin, ..., ini]


def dist_nodos(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ═══════════════════════════════════════════════════════════════════════════════
#  TERRENOS  (Etapa 2)
# ═══════════════════════════════════════════════════════════════════════════════
TERRENOS_INFO = {
    "suelo":  {"cost": 1, "color": C_SUELO,  "label": "Suelo  (c=1)"},
    "hierba": {"cost": 3, "color": C_HIERBA, "label": "Hierba (c=3)"},
    "lodo":   {"cost": 5, "color": C_LODO,   "label": "Lodo   (c=5)"},
}

# ═══════════════════════════════════════════════════════════════════════════════
#  GENERADORES — ETAPA 1
# ═══════════════════════════════════════════════════════════════════════════════

def gen_bfs(ini, fin, muros):
    """BFS — cola FIFO. Garantiza camino con menor número de saltos."""
    cola  = collections.deque([ini])
    padre = {ini: None}
    nv    = 0
    while cola:
        cur = cola.popleft()
        nv += 1
        yield "V", cur, nv, None
        if cur == fin:
            yield "C", reconstruir_camino(padre, fin), nv, None
            return
        for v in get_vecinos(cur, muros):
            if v not in padre:
                padre[v] = cur
                cola.append(v)
                yield "F", v, nv, None
    yield "X", None, nv, None


def gen_dfs(ini, fin, muros):
    """DFS — pila LIFO. Explora en profundidad antes de retroceder."""
    pila  = [ini]
    padre = {ini: None}
    nv    = 0
    while pila:
        cur = pila.pop()
        nv += 1
        yield "V", cur, nv, None
        if cur == fin:
            yield "C", reconstruir_camino(padre, fin), nv, None
            return
        for v in get_vecinos(cur, muros):
            if v not in padre:
                padre[v] = cur
                pila.append(v)
                yield "F", v, nv, None
    yield "X", None, nv, None


def gen_dls(ini, fin, muros, L):
    """Profundidad Limitada (DLS) — DFS restringido a profundidad ≤ L."""
    pila  = [(ini, 0)]
    padre = {ini: None}
    nv    = 0
    while pila:
        cur, prof = pila.pop()
        nv += 1
        yield "V", cur, nv, prof
        if cur == fin:
            yield "C", reconstruir_camino(padre, fin), nv, None
            return
        if prof < L:
            for v in get_vecinos(cur, muros):
                if v not in padre:
                    padre[v] = cur
                    pila.append((v, prof + 1))
                    yield "F", v, nv, prof + 1
    yield "X", None, nv, None


def gen_iddfs(ini, fin, muros, L_max=45):
    """
    Profundidad Iterativa (IDDFS).
    Ejecuta DLS con L=0, 1, 2, … hasta encontrar la meta.
    Combina completitud de BFS con uso de memoria de DFS.
    """
    total = 0
    for L in range(0, L_max + 1):
        yield "L", None, total, L
        pila  = [(ini, 0)]
        padre = {ini: None}
        while pila:
            cur, prof = pila.pop()
            total += 1
            yield "V", cur, total, L
            if cur == fin:
                yield "C", reconstruir_camino(padre, fin), total, None
                return
            if prof < L:
                for v in get_vecinos(cur, muros):
                    if v not in padre:
                        padre[v] = cur
                        pila.append((v, prof + 1))
                        yield "F", v, total, L
        yield "R", None, total, L
    yield "X", None, total, None


# ═══════════════════════════════════════════════════════════════════════════════
#  GENERADORES — ETAPA 2
# ═══════════════════════════════════════════════════════════════════════════════

def _h(pos, fin, modo):
    """Heurística: Manhattan o Euclidiana."""
    r, c   = pos
    fr, fc = fin
    if modo == "manhattan":
        return abs(r - fr) + abs(c - fc)
    return math.hypot(r - fr, c - fc)


def gen_greedy(ini, fin, muros, terreno_map, heur):
    """
    Búsqueda Voraz (Best-First Search).
    Expande el nodo con menor h(n); ignora el costo acumulado g(n).
    Rápido pero no garantiza el camino óptimo en costo.
    """
    padre    = {ini: None}
    g_acum   = {ini: 0}
    heap     = [(_h(ini, fin, heur), ini)]
    visitado = set()
    nv       = 0
    while heap:
        h_val, cur = heapq.heappop(heap)
        if cur in visitado:
            continue
        visitado.add(cur)
        nv += 1
        yield "V", cur, nv, round(g_acum.get(cur, 0), 2)
        if cur == fin:
            camino = reconstruir_camino(padre, fin)
            costo  = sum(terreno_map.get(n, 1) for n in camino[:-1])
            yield "C", camino, nv, round(costo, 2)
            return
        for v in get_vecinos(cur, muros):
            if v not in visitado and v not in padre:
                padre[v]  = cur
                g_acum[v] = g_acum.get(cur, 0) + terreno_map.get(v, 1)
                heapq.heappush(heap, (_h(v, fin, heur), v))
                yield "F", v, nv, round(g_acum[v], 2)
    yield "X", None, nv, None


def gen_astar(ini, fin, muros, terreno_map, heur):
    """
    A* — f(n) = g(n) + h(n).
    g(n): costo acumulado desde ini.
    h(n): heurística Manhattan o Euclidiana.
    Garantiza el camino de menor costo ponderado (óptimo si h es admisible).
    """
    g        = {ini: 0}
    padre    = {ini: None}
    heap     = [(_h(ini, fin, heur), 0, ini)]
    visitado = set()
    nv       = 0
    while heap:
        f_val, g_val, cur = heapq.heappop(heap)
        if cur in visitado:
            continue
        visitado.add(cur)
        nv += 1
        yield "V", cur, nv, round(g.get(cur, 0), 2)
        if cur == fin:
            yield "C", reconstruir_camino(padre, fin), nv, round(g[fin], 2)
            return
        for v in get_vecinos(cur, muros):
            c_mov = terreno_map.get(v, 1)
            g_new = g[cur] + c_mov
            if v not in g or g_new < g[v]:
                g[v]     = g_new
                padre[v] = cur
                f_new    = g_new + _h(v, fin, heur)
                heapq.heappush(heap, (f_new, g_new, v))
                yield "F", v, nv, round(g_new, 2)
    yield "X", None, nv, None


# ═══════════════════════════════════════════════════════════════════════════════
#  GENERADORES — ETAPA 3  (MST)
# ═══════════════════════════════════════════════════════════════════════════════

def gen_prim(nodos, raiz=None):
    """
    Algoritmo de Prim.
    Construye el MST expandiendo el árbol desde la raíz, eligiendo siempre
    la arista más barata que conecta un nodo nuevo al árbol actual.
    Estructura: montículo mínimo (min-heap) — O(E log E).
    """
    nlist = list(nodos)
    if len(nlist) < 2:
        yield "DONE", [], 0.0, 0
        return
    if raiz is None:
        raiz = nlist[0]

    en_arbol = {raiz}
    heap     = []
    for n in nlist:
        if n != raiz:
            heapq.heappush(heap, (dist_nodos(raiz, n), raiz, n))

    aristas_mst = []
    costo_total = 0.0
    paso        = 0

    while heap and len(en_arbol) < len(nlist):
        cost, u, v = heapq.heappop(heap)
        paso += 1
        yield "E_CONSIDER", (u, v), round(cost, 2), paso
        if v in en_arbol:
            yield "E_SKIP", (u, v), round(cost, 2), paso
            continue
        en_arbol.add(v)
        aristas_mst.append((u, v, round(cost, 2)))
        costo_total += cost
        yield "E_ADD", (u, v), round(cost, 2), paso
        for w in nlist:
            if w not in en_arbol:
                heapq.heappush(heap, (dist_nodos(v, w), v, w))

    yield "DONE", aristas_mst, round(costo_total, 2), paso


def gen_kruskal(nodos):
    """
    Algoritmo de Kruskal.
    Ordena todas las aristas de menor a mayor costo y las añade al MST
    si no forman un ciclo. Usa estructura Disjoint Set (Union-Find) con
    compresión de rutas y unión por rango — O(E log E).
    """
    nlist = list(nodos)
    if len(nlist) < 2:
        yield "DONE", [], 0.0, 0
        return

    # Generar y ordenar todas las aristas posibles
    todas = []
    for i in range(len(nlist)):
        for j in range(i + 1, len(nlist)):
            d = round(dist_nodos(nlist[i], nlist[j]), 2)
            todas.append((d, nlist[i], nlist[j]))
    todas.sort()

    # Disjoint Set (Union-Find)
    parent = {n: n for n in nlist}
    rank   = {n: 0  for n in nlist}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]   # compresión de rutas
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx == ry:
            return False                     # mismo componente → ciclo
        if rank[rx] < rank[ry]:
            rx, ry = ry, rx
        parent[ry] = rx
        if rank[rx] == rank[ry]:
            rank[rx] += 1
        return True

    aristas_mst = []
    costo_total = 0.0
    paso        = 0

    for cost, u, v in todas:
        paso += 1
        yield "E_CONSIDER", (u, v), cost, paso
        if union(u, v):
            aristas_mst.append((u, v, cost))
            costo_total += cost
            yield "E_ADD", (u, v), cost, paso
        else:
            yield "E_SKIP", (u, v), cost, paso

    yield "DONE", aristas_mst, round(costo_total, 2), paso


# ═══════════════════════════════════════════════════════════════════════════════
#  BOTÓN
# ═══════════════════════════════════════════════════════════════════════════════

class Btn:
    def __init__(self, texto, col=None, col_act=None):
        self.texto   = texto
        self.col     = col     or C_BTN
        self.col_act = col_act or C_BTN_ACT
        self.rect    = pygame.Rect(0, 0, 10, 10)
        self.activo  = False
        self._hover  = False

    def draw(self, surf):
        c = (self.col_act if self.activo
             else (C_BTN_HOV if self._hover else self.col))
        pygame.draw.rect(surf, c, self.rect, border_radius=s(4))
        pygame.draw.rect(surf, C_PBORDE, self.rect, 1, border_radius=s(4))
        t = F_MD.render(self.texto, True,
                        C_TITULO if self.activo else C_TEXTO)
        surf.blit(t, t.get_rect(center=self.rect.center))

    def hover(self, mp): self._hover = self.rect.collidepoint(mp)
    def hit(self, mp):   return self.rect.collidepoint(mp)


# ═══════════════════════════════════════════════════════════════════════════════
#  SIMULADOR
# ═══════════════════════════════════════════════════════════════════════════════

class Sim:
    _VIS  = {"BFS": C_BFS_VIS,  "DFS": C_DFS_VIS,
             "LIM": C_LIM_VIS,  "IDA": C_IDA_VIS,
             "GRD": C_GRD_VIS,  "AST": C_AST_VIS}
    _FRON = {"BFS": C_BFS_FRONT, "DFS": C_DFS_FRONT,
             "LIM": C_LIM_FRONT, "IDA": C_IDA_FRONT,
             "GRD": C_GRD_FRONT, "AST": C_AST_FRONT}

    def __init__(self):
        self._base_reset()

    # ── Inicialización ────────────────────────────────────────────────────────

    def _base_reset(self):
        # Mapa
        self.muros = construir_muros()
        self.ini   = (1, 1)
        self.fin   = (23, 23)
        # Terrenos (Etapa 2)
        self.terreno_tipo = {}    # (r,c) → "suelo"|"hierba"|"lodo"
        self.terreno_map  = {}    # (r,c) → int costo
        self.terreno_sel  = "hierba"
        self.heuristica   = "manhattan"
        # Visualización E1 & E2
        self.cols    = {}
        self.gen     = None
        self.running = False
        self.done    = False
        # Etapa 3 — MST
        self.nodos_e3        = []    # waypoints colocados
        self.aristas_mst     = []    # [(u, v, cost), ...]
        self.arista_consider = None  # ((u,v), color_consider) | None
        self.costo_mst       = 0.0
        self.pasos_e3        = 0
        # UI
        self.etapa        = 1
        self.alg          = "BFS"
        self.modo         = "muro"
        self.modo3        = "+"
        self.limite       = 10
        self.vel          = 20
        self.nv           = 0
        self.costo        = 0      # costo ponderado o saltos
        self.costo_saltos = 0      # siempre saltos (E2 comparación)
        self.nivel        = 0
        self.msg          = "Etapa 1 — Elige un algoritmo y presiona ▶ INICIAR"
        self.t_tick       = 0
        # Animacion del heroe
        self.hero_path    = []      # [ini, n1, ..., fin] tras hallar camino
        self.hero_step    = 0.0    # indice float a lo largo del path
        self.hero_walking = False   # True mientras camina
        self.hero_done    = False   # True cuando llego al tesoro
        self.hero_t_prev  = 0      # timestamp del frame anterior
        self.hero_dir     = (0, 1) # (dr, dc) direccion actual
        # Animacion del heroe — Etapa 3 (MST)
        self.hero3_pos     = None   # (fila, col) flotante, posición actual
        self.hero3_queue   = []     # cola de nodos destino pendientes de visitar
        self.tesoros_vis   = set()  # nodos_e3 ya recolectados
        self.recorrido_e3  = []     # recorrido final tras DONE (lista de nodos)
        self.recorrido_done = False

    def switch_etapa(self, etapa):
        """Cambia de etapa manteniendo el mapa pero reseteando la animación."""
        self.etapa   = etapa
        self.cols    = {}
        self.gen     = None
        self.running = False
        self.done    = False
        self.nv      = 0
        self.costo   = 0
        self.costo_saltos = 0
        self.nivel   = 0
        self.aristas_mst     = []
        self.arista_consider = None
        self.costo_mst       = 0.0
        self.pasos_e3        = 0
        self.hero_path    = []
        self.hero_step    = 0.0
        self.hero_walking = False
        self.hero_done    = False
        self.hero_dir     = (0, 1)
        self.hero3_pos      = None
        self.hero3_queue    = []
        self.tesoros_vis    = set()
        self.recorrido_e3   = []
        self.recorrido_done = False
        if etapa == 1:
            self.alg  = "BFS"
            self.modo = "muro"
            self.msg  = "Etapa 1 — BFS · DFS · P. Limitada · P. Iterativa"
        elif etapa == 2:
            self.alg  = "AST"
            self.modo = "muro"
            self.msg  = "Etapa 2 — Voraz · A*  |  Pinta terrenos, luego ejecuta"
        else:
            self.alg   = "PRIM"
            self.modo3 = "+"
            self.msg   = "Etapa 3 — Coloca nodos y ejecuta Prim o Kruskal"

    # ── Inicio / limpieza ────────────────────────────────────────────────────

    def start(self):
        self.cols         = {}
        self.nv           = 0
        self.costo        = 0
        self.costo_saltos = 0
        self.nivel        = 0
        self.aristas_mst     = []
        self.arista_consider = None
        self.costo_mst       = 0.0
        self.pasos_e3        = 0
        self.done    = False
        self.running = True

        # Reinicia animación del héroe en cada nueva ejecución
        self.hero_path    = []
        self.hero_step    = 0.0
        self.hero_walking = False
        self.hero_done    = False
        self.hero_dir     = (0, 1)

        if self.etapa == 1:
            gens = {
                "BFS": lambda: gen_bfs(self.ini, self.fin, self.muros),
                "DFS": lambda: gen_dfs(self.ini, self.fin, self.muros),
                "LIM": lambda: gen_dls(self.ini, self.fin, self.muros, self.limite),
                "IDA": lambda: gen_iddfs(self.ini, self.fin, self.muros),
            }
            msgs = {
                "BFS": "▶ BFS — amplitud (cola FIFO)...",
                "DFS": "▶ DFS — profundidad (pila LIFO)...",
                "LIM": f"▶ Prof. Limitada  L={self.limite}...",
                "IDA": "▶ Prof. Iterativa — iniciando en L=0...",
            }
            self.gen = gens[self.alg]()
            self.msg = msgs[self.alg]

        elif self.etapa == 2:
            heur = self.heuristica
            tm   = self.terreno_map
            gens = {
                "BFS": lambda: gen_bfs(self.ini, self.fin, self.muros),
                "GRD": lambda: gen_greedy(self.ini, self.fin, self.muros, tm, heur),
                "AST": lambda: gen_astar(self.ini, self.fin, self.muros, tm, heur),
            }
            hn = "Manhattan" if heur == "manhattan" else "Euclidiana"
            msgs = {
                "BFS": "▶ BFS (sin costo) — comparar nodos y costo con A*...",
                "GRD": f"▶ Voraz — h={hn}  (solo heurística, ignora g)...",
                "AST": f"▶ A*  f=g+h  |  h={hn}...",
            }
            self.gen = gens[self.alg]()
            self.msg = msgs[self.alg]

        else:  # etapa 3
            if len(self.nodos_e3) < 2:
                self.running = False
                self.msg = "⚠  Coloca al menos 2 nodos antes de ejecutar."
                return
            r0, c0 = self.nodos_e3[0]
            self.hero3_pos      = (float(r0), float(c0))
            self.hero3_queue    = []
            self.tesoros_vis    = {self.nodos_e3[0]}
            self.recorrido_e3   = []
            self.recorrido_done = False
            if self.alg == "PRIM":
                self.gen = gen_prim(self.nodos_e3, raiz=self.nodos_e3[0])
                self.msg = (f"▶ Prim — raíz: {self.nodos_e3[0]}   "
                            f"nodos: {len(self.nodos_e3)}")
            else:
                self.gen = gen_kruskal(self.nodos_e3)
                self.msg = (f"▶ Kruskal — {len(self.nodos_e3)} nodos, "
                            f"ordenando aristas...")

    def clear_cols(self):
        self.cols         = {}
        self.nv           = 0
        self.costo        = 0
        self.costo_saltos = 0
        self.nivel        = 0
        self.running      = False
        self.done         = False
        self.gen          = None
        if self.etapa == 3:
            self.aristas_mst     = []
            self.arista_consider = None
            self.costo_mst       = 0.0
            self.pasos_e3        = 0
            self.hero3_pos       = None
            self.hero3_queue     = []
            self.tesoros_vis     = set()
            self.recorrido_e3    = []
            self.recorrido_done  = False
        self.hero_path    = []
        self.hero_step    = 0.0
        self.hero_walking = False
        self.hero_done    = False
        self.hero_dir     = (0, 1)
        self.msg = "Colores limpiados — listo para nueva búsqueda."

    def clear_nodos(self):
        """Borra todos los waypoints y el MST (Etapa 3)."""
        self.nodos_e3        = []
        self.aristas_mst     = []
        self.arista_consider = None
        self.costo_mst       = 0.0
        self.pasos_e3        = 0
        self.nv              = 0
        self.running         = False
        self.done            = False
        self.gen             = None
        self.hero3_pos       = None
        self.hero3_queue     = []
        self.tesoros_vis     = set()
        self.recorrido_e3    = []
        self.recorrido_done  = False
        self.msg = "Nodos borrados. Coloca nuevos waypoints para el MST."

    def reset(self):
        self._base_reset()

    # ── Avance ───────────────────────────────────────────────────────────────

    def step(self):
        if not self.running or self.gen is None:
            return
        try:
            ev, data, n1, n2 = next(self.gen)
        except StopIteration:
            self.running = False
            self.done    = True
            return

        if self.etapa == 3:
            self._step_e3(ev, data, n1, n2)
        else:
            self._step_e12(ev, data, n1, n2)

    def advance_hero(self, dt):
        """Avanza al héroe a lo largo del camino hallado.

        dt : milisegundos transcurridos desde el frame anterior.
        Velocidad fija ~ 6 celdas/segundo, independiente de sim.vel.
        """
        if not self.hero_walking or len(self.hero_path) < 2:
            return

        CELDAS_POR_SEG = 6.0
        self.hero_step += (dt / 1000.0) * CELDAS_POR_SEG

        ultimo = len(self.hero_path) - 1
        if self.hero_step >= ultimo:
            self.hero_step    = float(ultimo)
            self.hero_walking = False
            self.hero_done    = True
            return

        # Actualiza dirección según el segmento actual
        idx = int(self.hero_step)
        a   = self.hero_path[idx]
        b   = self.hero_path[min(idx + 1, ultimo)]
        if a != b:
            self.hero_dir = (b[0] - a[0], b[1] - a[1])

    def hero_pos(self):
        """Posición actual (fila, col) en flotante para dibujar al héroe."""
        if not self.hero_path:
            r, c = self.ini
            return float(r), float(c)
        ultimo = len(self.hero_path) - 1
        if ultimo == 0 or self.hero_step >= ultimo:
            r, c = self.hero_path[-1]
            return float(r), float(c)

        idx  = int(self.hero_step)
        frac = self.hero_step - idx
        a    = self.hero_path[idx]
        b    = self.hero_path[min(idx + 1, ultimo)]
        return (a[0] + (b[0] - a[0]) * frac,
                a[1] + (b[1] - a[1]) * frac)

    # ── Manejadores internos ─────────────────────────────────────────────────

    def _step_e12(self, ev, data, nv, extra):
        """Procesa eventos de los algoritmos de Etapa 1 y 2."""
        self.nv = nv
        vc = self._VIS.get(self.alg, C_BFS_VIS)
        fc = self._FRON.get(self.alg, C_BFS_FRONT)

        if ev == "V":
            if data not in (self.ini, self.fin):
                self.cols[data] = vc

        elif ev == "F":
            if data not in (self.ini, self.fin) and data not in self.cols:
                self.cols[data] = fc

        elif ev == "C":
            for n in data:
                if n not in (self.ini, self.fin):
                    self.cols[n] = C_CAMINO
            self.costo_saltos = len(data) - 1
            if extra is not None:
                # A* o Greedy ya calculan g(fin)
                self.costo = extra
            elif self.etapa == 2:
                # BFS en Etapa 2: camino[:-1] = [fin,…,vecino_ini], excluye ini
                self.costo = sum(self.terreno_map.get(n, 1) for n in data[:-1])
            else:
                self.costo = self.costo_saltos
            self.running = False
            self.done    = True
            # ── Activar animación del héroe hacia el tesoro ───────────────────
            self.hero_path    = list(reversed(data))   # [ini, ..., fin]
            self.hero_step    = 0.0
            self.hero_walking = len(self.hero_path) > 1
            self.hero_done    = len(self.hero_path) <= 1
            if self.etapa == 2:
                self.msg = (f"✔ Meta encontrada!   Nodos: {nv}   "
                            f"Saltos: {self.costo_saltos}   "
                            f"Costo ponderado: {self.costo}")
            else:
                self.msg = (f"✔ ¡Meta encontrada!   "
                            f"Nodos explorados: {nv}   "
                            f"Longitud: {self.costo} pasos")

        elif ev == "X":
            self.running = False
            self.done    = True
            self.msg = f"✘  Sin camino disponible.  Nodos explorados: {nv}"

        elif ev == "L":
            self.nivel = extra
            self.msg   = (f"▶ IDDFS — iteración L={extra}   "
                          f"nodos acumulados: {nv}")

        elif ev == "R":
            borrar = [k for k, v in self.cols.items() if v in (vc, fc)]
            for k in borrar:
                del self.cols[k]

    def _step_e3(self, ev, data, n1, n2):
        """Procesa eventos de los algoritmos MST (Etapa 3)."""
        nombre    = "Prim" if self.alg == "PRIM" else "Kruskal"
        c_consid  = C_PRIM_CONS if self.alg == "PRIM" else C_KRUS_CONS

        if ev == "E_CONSIDER":
            self.arista_consider = (data, c_consid)
            self.pasos_e3        = n2
            self.msg = (f"▶ {nombre} — analizando arista "
                        f"{data[0]}↔{data[1]}  costo={n1:.2f}")

        elif ev == "E_ADD":
            self.aristas_mst.append((data[0], data[1], n1))
            self.costo_mst       = round(self.costo_mst + n1, 2)
            self.nv             += 1
            self.arista_consider = None
            self.pasos_e3        = n2
            # ── El héroe viaja hacia el nodo recién incorporado ───────────────
            u, v = data
            self.hero3_queue.append(v)

        elif ev == "E_SKIP":
            self.arista_consider = None

        elif ev == "DONE":
            self.running         = False
            self.done            = True
            self.arista_consider = None
            self.msg = (f"✔ {nombre} MST completo  |  "
                        f"Aristas: {len(self.aristas_mst)}  |  "
                        f"Costo total: {self.costo_mst:.2f}")
            self._preparar_recorrido_final()

    def _preparar_recorrido_final(self):
        """Calcula un recorrido DFS sobre el MST resultante (desde nodos_e3[0])
        y lo encola para que el héroe pase por todos los tesoros que falten."""
        if len(self.nodos_e3) < 2 or not self.aristas_mst:
            return
        adya = collections.defaultdict(list)
        for u, v, _ in self.aristas_mst:
            adya[u].append(v)
            adya[v].append(u)

        raiz = self.nodos_e3[0]
        visit = {raiz}
        orden = [raiz]

        def dfs(n):
            for m in adya[n]:
                if m not in visit:
                    visit.add(m)
                    orden.append(m)
                    dfs(m)
                    orden.append(n)   # regreso al padre (camino real sobre el árbol)

        dfs(raiz)

        self.recorrido_e3   = orden
        self.recorrido_done = False
        # Encola el recorrido completo para la animación final
        self.hero3_queue.extend(orden[1:])

    def advance_hero3(self, dt):
        """Mueve al héroe por la cola de nodos pendientes (Etapa 3)."""
        if self.hero3_pos is None or not self.hero3_queue:
            return

        CELDAS_POR_SEG = 6.0
        cur    = self.hero3_pos
        target = self.hero3_queue[0]
        tr, tc = float(target[0]), float(target[1])

        dx, dy = tr - cur[0], tc - cur[1]
        dist   = math.hypot(dx, dy)
        if dist < 1e-6:
            self.hero3_queue.pop(0)
            self.tesoros_vis.add(target)
            if not self.hero3_queue and self.recorrido_e3 and not self.recorrido_done:
                self.recorrido_done = True
                nombre = "Prim" if self.alg == "PRIM" else "Kruskal"
                total  = max(0, len(self.nodos_e3) - 1)
                self.msg = (f"✔ {nombre} MST completo  |  "
                            f"Costo total: {self.costo_mst:.2f}  |  "
                            f"🏆 Tesoros recolectados: {total}/{total}")
            return

        paso = (dt / 1000.0) * CELDAS_POR_SEG
        if paso >= dist:
            self.hero3_pos = (tr, tc)
            self.tesoros_vis.add(target)
            self.hero3_queue.pop(0)
            if not self.hero3_queue and self.recorrido_e3 and not self.recorrido_done:
                self.recorrido_done = True
                nombre = "Prim" if self.alg == "PRIM" else "Kruskal"
                total  = max(0, len(self.nodos_e3) - 1)
                self.msg = (f"✔ {nombre} MST completo  |  "
                            f"Costo total: {self.costo_mst:.2f}  |  "
                            f"🏆 Tesoros recolectados: {total}/{total}")
        else:
            self.hero3_pos = (cur[0] + dx / dist * paso,
                              cur[1] + dy / dist * paso)
            if abs(dx) > abs(dy):
                self.hero_dir = (1 if dx > 0 else -1, 0)
            elif dy != 0:
                self.hero_dir = (0, 1 if dy > 0 else -1)

    def hero3_display_pos(self):
        """Posición del héroe en Etapa 3 (para dibujarlo aunque no haya corrido)."""
        if self.hero3_pos is not None:
            return self.hero3_pos
        if self.nodos_e3:
            r, c = self.nodos_e3[0]
            return float(r), float(c)
        return None

    def _invalidar_mst_e3(self):
        """Limpia resultados de un MST/animación previa al cambiar waypoints."""
        self.aristas_mst     = []
        self.arista_consider = None
        self.costo_mst       = 0.0
        self.pasos_e3        = 0
        self.nv              = 0
        self.running         = False
        self.done            = False
        self.gen             = None
        self.hero3_pos       = None
        self.hero3_queue     = []
        self.tesoros_vis     = set()
        self.recorrido_e3    = []
        self.recorrido_done  = False
        if self.nodos_e3:
            self.msg = "Mapa de nodos modificado — presiona ▶ INICIAR de nuevo."
        else:
            self.msg = "Etapa 3 — Coloca nodos y ejecuta Prim o Kruskal"


# ═══════════════════════════════════════════════════════════════════════════════
#  BOTONES
# ═══════════════════════════════════════════════════════════════════════════════

def make_btns():
    b = {}

    # Etapa selector
    b["etapa"] = [
        Btn("Etapa 1", C_BTN_E1, C_BTN_E1A),
        Btn("Etapa 2", C_BTN_E2, C_BTN_E2A),
        Btn("Etapa 3", C_BTN_E3, C_BTN_E3A),
    ]
    b["etapa"][0].activo = True

    # Etapa 1 — algoritmos
    b["alg1"] = [Btn("BFS"), Btn("DFS"), Btn("P. Lim."), Btn("P. Iter.")]
    b["alg1"][0].activo = True

    # Etapa 2 — algoritmos
    b["alg2"] = [Btn("BFS"), Btn("Voraz"), Btn("A*")]
    b["alg2"][2].activo = True

    # Etapa 3 — algoritmos
    b["alg3"] = [Btn("Prim"), Btn("Kruskal")]
    b["alg3"][0].activo = True

    # Heurística (E2)
    b["heur"] = [Btn("Manhattan"), Btn("Euclid.")]
    b["heur"][0].activo = True

    # Terrenos (E2)
    b["terreno"] = [Btn("Suelo"), Btn("Hierba"), Btn("Lodo")]
    b["terreno"][1].activo = True

    # Profundidad
    b["lim_m"] = Btn("▼  L")
    b["lim_p"] = Btn("▲  L")

    # Velocidad
    b["vel_m"] = Btn("◀ Rápido")
    b["vel_p"] = Btn("▶ Lento")

    # Modo edición E1/E2  (índice 3 = Terreno, solo E2)
    b["modo"] = [Btn("Muros"), Btn("Inicio"), Btn("Meta"), Btn("Terreno")]
    b["modo"][0].activo = True

    # Modo edición E3
    b["modo3"] = [Btn("+ Nodo"), Btn("− Nodo")]
    b["modo3"][0].activo = True

    # Acciones
    b["run"]    = Btn("▶  INICIAR",      C_BTN_OK,  C_BTN_OK2)
    b["clear"]  = Btn("Limpiar colores", C_BTN)
    b["reset"]  = Btn("↺  Reset mapa",   C_BTN_ERR)
    b["clear3"] = Btn("Borrar nodos",    C_BTN_ERR)

    return b


# ═══════════════════════════════════════════════════════════════════════════════
#  PANEL LATERAL
# ═══════════════════════════════════════════════════════════════════════════════

def draw_panel(surf, sim, btns):
    px  = GRID_W
    W   = PANEL_W
    PAD = s(10)
    w   = W - PAD * 2
    GAP = s(5)
    h2  = (w - GAP) // 2
    h3  = (w - GAP * 2) // 3

    pygame.draw.rect(surf, C_PANEL, (px, 0, W, ALTO))
    pygame.draw.line(surf, C_PBORDE, (px, 0), (px, ALTO), 2)

    y = s(10)

    # ── helpers ───────────────────────────────────────────────────────────────
    def text(txt, f, col, cy=False):
        nonlocal y
        t  = f.render(txt, True, col)
        xp = px + (W - t.get_width()) // 2 if cy else px + PAD
        surf.blit(t, (xp, y))
        y += t.get_height() + s(2)

    def sep():
        nonlocal y
        y += s(4)
        pygame.draw.line(surf, C_SEP,
                         (px + PAD - 2, y), (px + W - PAD + 2, y))
        y += s(7)

    def row2(b1, b2, h=None):
        nonlocal y
        bh = h or s(28)
        b1.rect = pygame.Rect(px + PAD,           y, h2, bh)
        b2.rect = pygame.Rect(px + PAD + h2 + GAP, y, h2, bh)
        b1.draw(surf); b2.draw(surf)
        y += bh + s(5)

    def row3(bs, h=None):
        nonlocal y
        bh = h or s(26)
        for i, b in enumerate(bs):
            bx = px + PAD + i * (h3 + GAP)
            b.rect = pygame.Rect(bx, y, h3, bh)
            b.draw(surf)
        y += bh + s(5)

    def row_full(b, h=None):
        nonlocal y
        bh = h or s(32)
        b.rect = pygame.Rect(px + PAD, y, w, bh)
        b.draw(surf)
        y += bh + s(4)

    # ── Título ────────────────────────────────────────────────────────────────
    text("MAZMORRA",                 F_LG, C_TITULO, cy=True)
    text("Visualizador de Algoritmos", F_SM, C_SUB,  cy=True)
    sep()

    # ── Selector de etapa ─────────────────────────────────────────────────────
    text("ETAPA", F_MD, C_SUB)
    row3(btns["etapa"])
    sep()

    # ── Algoritmo ─────────────────────────────────────────────────────────────
    text("ALGORITMO", F_MD, C_SUB)
    if sim.etapa == 1:
        row2(btns["alg1"][0], btns["alg1"][1])
        row2(btns["alg1"][2], btns["alg1"][3])
    elif sim.etapa == 2:
        row3(btns["alg2"])
        if sim.alg in ("GRD", "AST"):
            text("Heurística:", F_SM, C_SUB)
            row2(btns["heur"][0], btns["heur"][1])
    else:
        row2(btns["alg3"][0], btns["alg3"][1])
    sep()

    # ── Profundidad limitada ───────────────────────────────────────────────────
    if sim.etapa == 1 and sim.alg == "LIM":
        text(f"Límite:  L = {sim.limite}", F_MD, C_SUB)
        row2(btns["lim_m"], btns["lim_p"])
        sep()

    if sim.etapa == 1 and sim.alg == "IDA" and sim.running:
        text(f"Iteración actual:  L = {sim.nivel}", F_MD, C_SUB)
        sep()

    # ── Velocidad ─────────────────────────────────────────────────────────────
    vel_txt = "máx" if sim.vel == 0 else f"{sim.vel} ms"
    text(f"Velocidad: {vel_txt} / paso", F_MD, C_SUB)
    row2(btns["vel_m"], btns["vel_p"])
    sep()

    # ── Modo edición ──────────────────────────────────────────────────────────
    text("MODO EDICIÓN", F_MD, C_SUB)
    if sim.etapa == 3:
        row2(btns["modo3"][0], btns["modo3"][1])
        n_nd = len(sim.nodos_e3)
        text(f"Nodos colocados: {n_nd}", F_SM, C_TEXTO)
        if n_nd >= 2:
            text(f"Aristas posibles: {n_nd*(n_nd-1)//2}", F_SM, C_TEXTO)
        if sim.alg == "PRIM" and n_nd > 0:
            text(f"Raíz Prim: nodo 0 {sim.nodos_e3[0]}", F_SM, C_SUB)
    else:
        row3(btns["modo"][:3])
        if sim.etapa == 2:
            row_full(btns["modo"][3], s(26))
            if sim.modo == "terreno":
                text("Tipo de terreno:", F_SM, C_SUB)
                row3(btns["terreno"])
        text("(clic dcho. elimina muro)", F_SM, C_SUB)
    sep()

    # ── Acciones ──────────────────────────────────────────────────────────────
    row_full(btns["run"],   s(34))
    row_full(btns["clear"], s(28))
    if sim.etapa == 3:
        row_full(btns["clear3"], s(28))
    row_full(btns["reset"], s(28))
    sep()

    # ── Estadísticas ──────────────────────────────────────────────────────────
    if y < ALTO - STATUS_H - s(70):
        text("ESTADÍSTICAS", F_MD, C_SUB)
        if sim.etapa == 3:
            text(f"Aristas MST      : {len(sim.aristas_mst)}", F_SM, C_TEXTO)
            text(f"Costo total MST  : {sim.costo_mst:.2f}",   F_SM, C_TEXTO)
            text(f"Pasos analizados : {sim.pasos_e3}",        F_SM, C_TEXTO)
        elif sim.etapa == 2:
            text(f"Nodos explorados : {sim.nv}",          F_SM, C_TEXTO)
            text(f"Costo ponderado  : {sim.costo}",       F_SM, C_TEXTO)
            text(f"Longitud (saltos): {sim.costo_saltos}", F_SM, C_TEXTO)
        else:
            text(f"Nodos explorados : {sim.nv}",   F_SM, C_TEXTO)
            text(f"Longitud camino  : {sim.costo}", F_SM, C_TEXTO)
        sep()

    # ── Leyenda ───────────────────────────────────────────────────────────────
    if sim.etapa == 1:
        leyenda = [
            (C_INICIO,  "Inicio"),
            (C_META,    "Meta"),
            (C_MURO,    "Muro"),
            (C_CAMINO,  "Camino final"),
            (C_BFS_VIS, "BFS  — explorado"),
            (C_DFS_VIS, "DFS  — explorado"),
            (C_LIM_VIS, "P.Limitada — exp."),
            (C_IDA_VIS, "P.Iterativa — exp."),
        ]
    elif sim.etapa == 2:
        leyenda = [
            (C_INICIO,  "Inicio"),
            (C_META,    "Meta"),
            (C_MURO,    "Muro"),
            (C_CAMINO,  "Camino final"),
            (C_SUELO,   "Suelo  (c=1)"),
            (C_HIERBA,  "Hierba (c=3)"),
            (C_LODO,    "Lodo   (c=5)"),
            (C_BFS_VIS, "BFS  — explorado"),
            (C_GRD_VIS, "Voraz — explorado"),
            (C_AST_VIS, "A*   — explorado"),
        ]
    else:
        leyenda = [
            (C_NODO_RAIZ,  "Nodo raíz (Prim)"),
            (C_NODO_MST,   "Nodo waypoint"),
            (C_ARISTA_ADD, "Arista MST añadida"),
            (C_PRIM_CONS,  "Prim — considera"),
            (C_KRUS_CONS,  "Kruskal — considera"),
        ]

    if y < ALTO - STATUS_H - s(10):
        ico  = s(13)
        paso = max(ico + s(3), F_SM.get_height() + s(2))
        for col, nombre in leyenda:
            if y + paso > ALTO - STATUS_H - s(4):
                break
            pygame.draw.rect(surf, col,
                             (px + PAD, y + 1, ico, ico),
                             border_radius=s(3))
            pygame.draw.rect(surf, C_PBORDE,
                             (px + PAD, y + 1, ico, ico), 1,
                             border_radius=s(3))
            t = F_SM.render(nombre, True, C_TEXTO)
            surf.blit(t, (px + PAD + ico + s(5),
                          y + (ico - t.get_height()) // 2 + 1))
            y += paso


# ═══════════════════════════════════════════════════════════════════════════════
#  DIBUJOS DE JUEGO — Tesoro y Héroe
# ═══════════════════════════════════════════════════════════════════════════════

def draw_treasure(surf, cx, cy, size, found=False):
    """
    Dibuja un cofre del tesoro pixelart centrado en (cx, cy).
    size   : tamaño de la celda en píxeles.
    found  : True cuando el algoritmo llegó → activa destellos animados.
    """
    t = pygame.time.get_ticks()

    # ── Dimensiones del cofre ────────────────────────────────────────────────
    W  = max(10, int(size * 0.74))   # ancho total
    H  = max(8,  int(size * 0.60))   # alto total
    lh = int(H * 0.40)               # alto de la tapa
    bh = H - lh                      # alto del cuerpo
    x0 = cx - W // 2
    y0 = cy - H // 2 + int(size * 0.04)

    # ── Brillo de fondo animado cuando se llega al tesoro ───────────────────
    if found:
        pulse = abs(math.sin(t / 280))
        glow  = int(pulse * 70)
        gw    = int(size * 0.88)
        g_col = (min(255, 170 + glow), min(255, 120 + glow // 2), 0)
        pygame.draw.rect(surf, g_col,
                         (cx - gw // 2, cy - gw // 2, gw, gw),
                         border_radius=int(size * 0.18))

    # ── Sombra del cofre ────────────────────────────────────────────────────
    sha = int(size * 0.05)
    pygame.draw.rect(surf, (20, 12, 4),
                     (x0 + sha, y0 + lh + sha, W, bh),
                     border_radius=int(bh * 0.22))

    # ── Cuerpo (marrón oscuro) ───────────────────────────────────────────────
    body_col = (108, 56, 18)
    pygame.draw.rect(surf, body_col,
                     (x0, y0 + lh, W, bh),
                     border_radius=int(bh * 0.22))

    # ── Bandas metálicas verticales del cuerpo ───────────────────────────────
    bv = max(2, int(W * 0.09))
    band_col = (195, 158, 32)
    pygame.draw.rect(surf, band_col, (x0,           y0 + lh, bv, bh))
    pygame.draw.rect(surf, band_col, (x0 + W - bv,  y0 + lh, bv, bh))
    # Franja horizontal central del cuerpo
    fh = max(2, int(bh * 0.28))
    fy = y0 + lh + (bh - fh) // 2
    pygame.draw.rect(surf, band_col, (x0, fy, W, fh))

    # ── Tapa (marrón medio, ligeramente saliente) ────────────────────────────
    lid_inset = max(1, int(W * 0.05))
    lid_rect  = pygame.Rect(x0 - lid_inset, y0, W + lid_inset * 2, lh + 2)
    lid_col   = (148, 84, 30)
    pygame.draw.rect(surf, lid_col, lid_rect, border_radius=int(lh * 0.5))
    # Borde dorado de la tapa
    pygame.draw.rect(surf, band_col, lid_rect,
                     max(1, int(size * 0.045)),
                     border_radius=int(lh * 0.5))
    # Reflejo interior de la tapa
    ref_col = (175, 108, 48)
    ri = max(2, int(W * 0.12))
    pygame.draw.rect(surf, ref_col,
                     (x0 + ri, y0 + int(lh * 0.18),
                      W - ri * 2, int(lh * 0.38)),
                     border_radius=int(lh * 0.25))

    # ── Monedas asomando entre tapa y cuerpo ────────────────────────────────
    coin_col  = (255, 210, 25)
    coin_col2 = (195, 155, 15)
    coin_r    = max(2, int(size * 0.058))
    for dx_frac in (-0.24, 0.0, 0.24):
        ccx = cx + int(W * dx_frac)
        ccy = y0 + lh
        pygame.draw.circle(surf, coin_col,  (ccx, ccy), coin_r)
        pygame.draw.circle(surf, coin_col2, (ccx, ccy), coin_r, max(1, coin_r // 3))

    # ── Cerradura central ────────────────────────────────────────────────────
    lock_r  = max(3, int(size * 0.10))
    lock_cx = cx
    lock_cy = y0 + lh
    # Aro exterior
    pygame.draw.circle(surf, (215, 178, 28), (lock_cx, lock_cy), lock_r)
    pygame.draw.circle(surf, (255, 228, 70), (lock_cx, lock_cy), lock_r,
                       max(1, lock_r // 3))
    # Ojo de la cerradura
    pygame.draw.circle(surf, (40, 22, 8),
                       (lock_cx, lock_cy - lock_r // 5), max(1, lock_r // 3))

    # ── Destellos orbitales cuando la meta fue alcanzada ────────────────────
    if found:
        # Partículas orbitando
        spark_col = (255, 240, 80)
        n = 7
        for i in range(n):
            angle = (t / 700 + i * (2 * math.pi / n)) % (2 * math.pi)
            dist  = int(size * 0.37) + int(math.sin(t / 210 + i) * size * 0.06)
            sx    = cx + int(math.cos(angle) * dist)
            sy    = cy + int(math.sin(angle) * dist * 0.65)
            sr    = max(2, int(size * 0.07 + math.sin(t / 190 + i * 1.4) * size * 0.03))
            pygame.draw.circle(surf, spark_col, (sx, sy), sr)

        # Estrella de 4 puntas parpadeante
        star_len = max(3, int(size * 0.15 * abs(math.sin(t / 240))))
        star_col = (255, 255, 200)
        for dx2, dy2 in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            pygame.draw.line(surf, star_col,
                             (cx, cy - int(H * 0.2)),
                             (cx + dx2 * star_len,
                              cy - int(H * 0.2) + dy2 * star_len),
                             max(1, star_len // 4))


def draw_hero(surf, cx, cy, size):
    """
    Dibuja un pequeño héroe (espada + capa) centrado en (cx, cy).
    Sirve como marcador del punto de inicio.
    """
    # ── Cuerpo / capa ────────────────────────────────────────────────────────
    cape_col  = (180, 30, 30)         # capa roja
    body_col  = (70, 100, 180)        # túnica azul
    skin_col  = (230, 185, 120)       # piel

    bw  = max(5, int(size * 0.28))    # ancho cuerpo
    bh  = max(5, int(size * 0.30))    # alto cuerpo
    bx  = cx - bw // 2
    by  = cy - int(size * 0.05)

    # Capa (detrás)
    cw  = int(bw * 1.5)
    ch  = int(bh * 1.2)
    pygame.draw.rect(surf, cape_col,
                     (cx - cw // 2, by - int(bh * 0.1), cw, ch),
                     border_radius=int(ch * 0.25))

    # Cuerpo
    pygame.draw.rect(surf, body_col,
                     (bx, by, bw, bh),
                     border_radius=int(bw * 0.3))

    # Cabeza
    hr = max(4, int(size * 0.155))
    pygame.draw.circle(surf, skin_col, (cx, by - hr + int(hr * 0.3)), hr)
    # Casco dorado
    helmet_col = (210, 170, 20)
    pygame.draw.arc(surf, helmet_col,
                    (cx - hr, by - hr * 2 + int(hr * 0.3),
                     hr * 2, hr * 2),
                    0, math.pi,
                    max(2, int(hr * 0.55)))

    # ── Espada ───────────────────────────────────────────────────────────────
    sw   = max(1, int(size * 0.06))    # ancho de la hoja
    sh   = max(6, int(size * 0.40))    # largo de la hoja
    sx   = cx + bw // 2 + max(2, int(size * 0.05))
    sy   = by - int(size * 0.05)
    blade_col  = (200, 215, 230)       # acero
    handle_col = (130, 85, 30)         # empuñadura marrón
    guard_col  = (190, 160, 25)        # guarda dorada

    # Hoja
    pygame.draw.rect(surf, blade_col,  (sx, sy - sh, sw, sh))
    # Punta
    pygame.draw.polygon(surf, blade_col,
                        [(sx, sy - sh - int(size * 0.08)),
                         (sx + sw, sy - sh),
                         (sx - sw // 2, sy - sh)])
    # Guarda (cruz)
    gw = max(4, int(size * 0.18))
    pygame.draw.rect(surf, guard_col,  (sx - gw // 2, sy - 2, gw, max(2, sw + 1)))
    # Empuñadura
    pygame.draw.rect(surf, handle_col, (sx, sy, sw, max(3, int(size * 0.12))))

    # ── Etiqueta "S" pequeña ─────────────────────────────────────────────────
    lbl = F_SM.render("S", True, (255, 255, 255))
    shadow = F_SM.render("S", True, (20, 0, 0))
    surf.blit(shadow, shadow.get_rect(
        center=(cx - bw // 2 + 1, by + bh + int(size * 0.07) + 1)))
    surf.blit(lbl,    lbl.get_rect(
        center=(cx - bw // 2,     by + bh + int(size * 0.07))))


# ═══════════════════════════════════════════════════════════════════════════════
#  CUADRÍCULA
# ═══════════════════════════════════════════════════════════════════════════════

def draw_grid(surf, sim):
    borde = max(1, TAM // 28)

    for r in range(FILAS):
        for c in range(COLS):
            pos = (r, c)
            if pos in sim.muros:
                col = C_MURO
            elif sim.etapa < 3 and pos == sim.ini:
                col = C_INICIO
            elif sim.etapa < 3 and pos == sim.fin:
                # Fondo oscuro dorado para la celda del tesoro
                col = ( 55, 40, 8)
                if pos in sim.cols:     # el algoritmo llegó aquí → camino dorado
                    col = C_CAMINO
            elif pos in sim.cols:
                col = sim.cols[pos]
            elif sim.etapa == 2 and pos in sim.terreno_tipo:
                col = TERRENOS_INFO[sim.terreno_tipo[pos]]["color"]
            else:
                shade = -8 if (r + c) % 2 == 0 else 0
                col   = tuple(max(0, v + shade) for v in C_SUELO)
            pygame.draw.rect(surf, col,
                             (c * TAM, r * TAM, TAM - borde, TAM - borde))

    # ── Héroe en el inicio / Tesoro en la meta ────────────────────────────────
    if sim.etapa < 3:
        # Héroe (en su posición animada a lo largo del camino)
        rh, ch = sim.hero_pos()
        draw_hero(surf, ch * TAM + TAM // 2, rh * TAM + TAM // 2, TAM)

        # Tesoro (found=True activa destellos cuando el héroe llega)
        found = sim.hero_done and sim.costo_saltos > 0
        r1, c1 = sim.fin
        draw_treasure(surf, c1 * TAM + TAM // 2, r1 * TAM + TAM // 2,
                      TAM, found=found)

    # ── Etapa 3: MST ──────────────────────────────────────────────────────────
    if sim.etapa == 3:
        # Aristas confirmadas del MST
        for u, v, cost in sim.aristas_mst:
            pu = (u[1] * TAM + TAM // 2, u[0] * TAM + TAM // 2)
            pv = (v[1] * TAM + TAM // 2, v[0] * TAM + TAM // 2)
            pygame.draw.line(surf, C_ARISTA_ADD, pu, pv, max(3, TAM // 6))
            # Etiqueta de costo en el punto medio
            mx, my = (pu[0] + pv[0]) // 2, (pu[1] + pv[1]) // 2
            lbl    = F_SM.render(f"{cost:.1f}", True, C_TITULO)
            bg     = pygame.Surface((lbl.get_width() + 4, lbl.get_height() + 2),
                                    pygame.SRCALPHA)
            bg.fill((20, 16, 10, 190))
            surf.blit(bg,  (mx - lbl.get_width() // 2 - 2,
                            my - lbl.get_height() // 2 - 1))
            surf.blit(lbl, lbl.get_rect(center=(mx, my)))

        # Arista en consideración actual
        if sim.arista_consider:
            (u, v), c_col = sim.arista_consider
            pu = (u[1] * TAM + TAM // 2, u[0] * TAM + TAM // 2)
            pv = (v[1] * TAM + TAM // 2, v[0] * TAM + TAM // 2)
            pygame.draw.line(surf, c_col, pu, pv, max(2, TAM // 10))

        # Waypoints — el nodo 0 es la base del héroe; los demás son tesoros
        for i, nd in enumerate(sim.nodos_e3):
            r0, c0 = nd
            cx_p   = c0 * TAM + TAM // 2
            cy_p   = r0 * TAM + TAM // 2

            if i == 0:
                # Marca de "base" bajo el héroe
                rad = max(7, TAM // 3)
                pygame.draw.circle(surf, C_NODO_RAIZ, (cx_p, cy_p), rad)
                pygame.draw.circle(surf, C_FONDO,     (cx_p, cy_p), rad, 2)
                etq = F_SM.render("0", True, C_FONDO)
                surf.blit(etq, etq.get_rect(center=(cx_p, cy_p)))
                continue

            recolectado = nd in sim.tesoros_vis
            if recolectado:
                rad   = max(7, TAM // 3)
                pygame.draw.circle(surf, C_NODO_MST, (cx_p, cy_p), rad)
                pygame.draw.circle(surf, C_FONDO,    (cx_p, cy_p), rad, 2)
                etq = F_SM.render(str(i), True, C_FONDO)
                surf.blit(etq, etq.get_rect(center=(cx_p, cy_p)))
                # destello de "recolectado"
                check = F_SM.render("✔", True, (255, 235, 120))
                surf.blit(check, check.get_rect(center=(cx_p, cy_p - rad - s(8))))
            else:
                # Cofre pendiente como tesoro a recolectar
                draw_treasure(surf, cx_p, cy_p, TAM, found=False)
                etq = F_SM.render(str(i), True, C_TITULO)
                surf.blit(etq, etq.get_rect(center=(cx_p, cy_p + TAM // 2 + s(6))))

        # Héroe (posición animada en la base o recorriendo el MST)
        hpos = sim.hero3_display_pos()
        if hpos is not None:
            rh, ch = hpos
            draw_hero(surf, ch * TAM + TAM // 2, rh * TAM + TAM // 2, TAM)


def draw_status(surf, sim):
    y0 = ALTO - STATUS_H
    pygame.draw.rect(surf, C_PANEL,  (0, y0, ANCHO, STATUS_H))
    pygame.draw.line(surf, C_PBORDE, (0, y0), (ANCHO, y0))
    col = C_TITULO if sim.done else C_TEXTO
    t   = F_MD.render(sim.msg, True, col)
    surf.blit(t, (s(10), y0 + (STATUS_H - t.get_height()) // 2))


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def _reset_btns(btns):
    """Vuelve todos los botones de estado al estado por defecto."""
    for bb in btns["etapa"]:   bb.activo = False
    btns["etapa"][0].activo  = True
    for bb in btns["alg1"]:    bb.activo = False
    btns["alg1"][0].activo   = True
    for bb in btns["alg2"]:    bb.activo = False
    btns["alg2"][2].activo   = True
    for bb in btns["alg3"]:    bb.activo = False
    btns["alg3"][0].activo   = True
    for bb in btns["modo"]:    bb.activo = False
    btns["modo"][0].activo   = True
    for bb in btns["modo3"]:   bb.activo = False
    btns["modo3"][0].activo  = True
    for bb in btns["heur"]:    bb.activo = False
    btns["heur"][0].activo   = True
    for bb in btns["terreno"]: bb.activo = False
    btns["terreno"][1].activo = True


def main():
    pygame.init()
    pygame.font.init()
    init_layout()

    win   = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption(
        "⚔  Mazmorra — Visualizador  E1·BFS/DFS/PL/PI  "
        "E2·Voraz/A*  E3·Prim/Kruskal")
    clock = pygame.time.Clock()
    sim   = Sim()
    btns  = make_btns()

    ALG1_KEYS  = ["BFS", "DFS", "LIM", "IDA"]
    ALG2_KEYS  = ["BFS", "GRD", "AST"]
    ALG3_KEYS  = ["PRIM", "KRUS"]
    MODO_KEYS  = ["muro", "inicio", "fin", "terreno"]
    MODO3_KEYS = ["+", "-"]
    HEUR_KEYS  = ["manhattan", "euclidiana"]
    TERR_KEYS  = ["suelo", "hierba", "lodo"]

    while True:
        mp = pygame.mouse.get_pos()

        # Hover
        for b in btns["etapa"]:   b.hover(mp)
        for b in btns["alg1"]:    b.hover(mp)
        for b in btns["alg2"]:    b.hover(mp)
        for b in btns["alg3"]:    b.hover(mp)
        for b in btns["heur"]:    b.hover(mp)
        for b in btns["terreno"]: b.hover(mp)
        for b in btns["modo"]:    b.hover(mp)
        for b in btns["modo3"]:   b.hover(mp)
        for k in ("lim_m", "lim_p", "vel_m", "vel_p",
                  "run", "clear", "reset", "clear3"):
            btns[k].hover(mp)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if ev.type == pygame.MOUSEBUTTONDOWN:
                mx, my = ev.pos

                # ── Cuadrícula ────────────────────────────────────────────────
                if mx < GRID_W and my < GRID_W and not sim.running:
                    r, c = my // TAM, mx // TAM
                    if 0 <= r < FILAS and 0 <= c < COLS:
                        pos = (r, c)

                        if sim.etapa == 3:
                            if ev.button == 1:
                                if sim.modo3 == "+":
                                    if pos not in sim.muros and pos not in sim.nodos_e3:
                                        sim.nodos_e3.append(pos)
                                        sim._invalidar_mst_e3()
                                else:
                                    if pos in sim.nodos_e3:
                                        sim.nodos_e3.remove(pos)
                                        sim._invalidar_mst_e3()
                            elif ev.button == 3:
                                if pos in sim.nodos_e3:
                                    sim.nodos_e3.remove(pos)
                                    sim._invalidar_mst_e3()
                        else:
                            if ev.button == 1:
                                if sim.modo == "muro":
                                    if pos not in (sim.ini, sim.fin):
                                        sim.muros.add(pos)
                                elif sim.modo == "inicio":
                                    if pos not in sim.muros and pos != sim.fin:
                                        sim.ini = pos
                                elif sim.modo == "fin":
                                    if pos not in sim.muros and pos != sim.ini:
                                        sim.fin = pos
                                elif sim.modo == "terreno" and sim.etapa == 2:
                                    if pos not in sim.muros and pos not in (sim.ini, sim.fin):
                                        sim.terreno_tipo[pos] = sim.terreno_sel
                                        sim.terreno_map[pos]  = TERRENOS_INFO[sim.terreno_sel]["cost"]
                            elif ev.button == 3:
                                sim.muros.discard(pos)
                                if sim.etapa == 2:
                                    sim.terreno_tipo.pop(pos, None)
                                    sim.terreno_map.pop(pos, None)

                # ── Panel ─────────────────────────────────────────────────────
                else:
                    # Etapa selector
                    for i, b in enumerate(btns["etapa"]):
                        if b.hit(ev.pos):
                            sim.switch_etapa(i + 1)
                            for bb in btns["etapa"]: bb.activo = False
                            b.activo = True
                            # Restaurar botón de algoritmo activo
                            if i == 0:
                                for bb in btns["alg1"]: bb.activo = False
                                btns["alg1"][0].activo = True
                            elif i == 1:
                                for bb in btns["alg2"]: bb.activo = False
                                btns["alg2"][2].activo = True
                            else:
                                for bb in btns["alg3"]: bb.activo = False
                                btns["alg3"][0].activo = True

                    # Algoritmos
                    if sim.etapa == 1:
                        for i, b in enumerate(btns["alg1"]):
                            if b.hit(ev.pos):
                                sim.alg = ALG1_KEYS[i]
                                for bb in btns["alg1"]: bb.activo = False
                                b.activo = True
                    elif sim.etapa == 2:
                        for i, b in enumerate(btns["alg2"]):
                            if b.hit(ev.pos):
                                sim.alg = ALG2_KEYS[i]
                                for bb in btns["alg2"]: bb.activo = False
                                b.activo = True
                        for i, b in enumerate(btns["heur"]):
                            if b.hit(ev.pos):
                                sim.heuristica = HEUR_KEYS[i]
                                for bb in btns["heur"]: bb.activo = False
                                b.activo = True
                    else:
                        for i, b in enumerate(btns["alg3"]):
                            if b.hit(ev.pos):
                                sim.alg = ALG3_KEYS[i]
                                for bb in btns["alg3"]: bb.activo = False
                                b.activo = True

                    # Modo edición E1/E2
                    if sim.etapa in (1, 2):
                        n_modos = 3 if sim.etapa == 1 else 4
                        for i in range(n_modos):
                            if btns["modo"][i].hit(ev.pos):
                                sim.modo = MODO_KEYS[i]
                                for bb in btns["modo"]: bb.activo = False
                                btns["modo"][i].activo = True
                        if sim.etapa == 2:
                            for i, b in enumerate(btns["terreno"]):
                                if b.hit(ev.pos):
                                    sim.terreno_sel = TERR_KEYS[i]
                                    for bb in btns["terreno"]: bb.activo = False
                                    b.activo = True

                    # Modo edición E3
                    if sim.etapa == 3:
                        for i, b in enumerate(btns["modo3"]):
                            if b.hit(ev.pos):
                                sim.modo3 = MODO3_KEYS[i]
                                for bb in btns["modo3"]: bb.activo = False
                                b.activo = True

                    # Profundidad / Velocidad
                    if btns["lim_m"].hit(ev.pos): sim.limite = max(1,   sim.limite - 1)
                    if btns["lim_p"].hit(ev.pos): sim.limite = min(50,  sim.limite + 1)
                    if btns["vel_m"].hit(ev.pos): sim.vel    = max(0,   sim.vel    - 5)
                    if btns["vel_p"].hit(ev.pos): sim.vel    = min(200, sim.vel    + 10)

                    # Acciones
                    if btns["run"].hit(ev.pos) and not sim.running:
                        sim.start()
                    if btns["clear"].hit(ev.pos):
                        sim.clear_cols()
                    if btns["reset"].hit(ev.pos):
                        sim.reset()
                        _reset_btns(btns)
                    if btns["clear3"].hit(ev.pos) and sim.etapa == 3:
                        sim.clear_nodos()

        # ── Arrastrar muros / terrenos ─────────────────────────────────────────
        if not sim.running and sim.etapa in (1, 2):
            pressed = pygame.mouse.get_pressed()
            mx, my  = mp
            if mx < GRID_W and my < GRID_W:
                r, c = my // TAM, mx // TAM
                if 0 <= r < FILAS and 0 <= c < COLS:
                    pos = (r, c)
                    if pressed[0]:
                        if sim.modo == "muro" and pos not in (sim.ini, sim.fin):
                            sim.muros.add(pos)
                        elif sim.modo == "terreno" and sim.etapa == 2:
                            if pos not in sim.muros and pos not in (sim.ini, sim.fin):
                                sim.terreno_tipo[pos] = sim.terreno_sel
                                sim.terreno_map[pos]  = TERRENOS_INFO[sim.terreno_sel]["cost"]
                    if pressed[2] and sim.modo == "muro":
                        sim.muros.discard(pos)
                        if sim.etapa == 2:
                            sim.terreno_tipo.pop(pos, None)
                            sim.terreno_map.pop(pos, None)

        # ── Avanzar algoritmo ──────────────────────────────────────────────────
        if sim.running:
            now = pygame.time.get_ticks()
            if now - sim.t_tick >= sim.vel:
                sim.t_tick = now
                if sim.vel == 0:
                    steps = 60
                elif sim.vel < 15:
                    steps = max(1, 15 // max(1, sim.vel))
                else:
                    steps = 1
                for _ in range(steps):
                    sim.step()
                    if not sim.running:
                        break

        # ── Animación del héroe hacia el tesoro ────────────────────────────────
        if sim.etapa == 3:
            now_h = pygame.time.get_ticks()
            dt    = now_h - sim.hero_t_prev if sim.hero_t_prev else 0
            sim.hero_t_prev = now_h
            sim.advance_hero3(dt)
        elif sim.hero_walking:
            now_h = pygame.time.get_ticks()
            dt    = now_h - sim.hero_t_prev if sim.hero_t_prev else 0
            sim.hero_t_prev = now_h
            sim.advance_hero(dt)
        else:
            sim.hero_t_prev = pygame.time.get_ticks()

        # ── Render ────────────────────────────────────────────────────────────
        win.fill(C_FONDO)
        draw_grid(win, sim)
        draw_panel(win, sim, btns)
        draw_status(win, sim)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()