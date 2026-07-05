import pygame
import sys
import random

# ==========================================
# 1. CONFIGURACIÓN INICIAL (ESTILO ARCADE)
# ==========================================
C_FONDO = (20, 15, 30)
C_PANEL = (35, 35, 45)
C_TEXTO = (0, 255, 255)
C_TEXTO_DARK = (20, 20, 20)
C_DESTACADO = (57, 255, 20)
C_ALERTA = (255, 0, 85)
C_QUANTUM = (255, 215, 0)

NOMBRES_APPS = [
    "WhatsApp", "Discord", "Spotify", "Chrome",
    "PyCharm", "Valorant", "Steam", "VirtualBox",
    "PostgreSQL", "Word", "Zoom"
]


class Proceso:
    def __init__(self, pid, rafaga, nombre):
        self.pid = pid
        self.nombre = nombre
        self.rafaga_total = rafaga
        self.rafaga_restante = rafaga
        self.tiempo_espera = 0
        self.color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))


# Variables Globales del SO
QUANTUM_MAX = 3
procesos_listos = []
procesos_terminados = []
proceso_actual = None
quantum_restante = 0
contador_procesos = 1
tiempo_sistema = 0

# Hardware, Control y Animación
cpu_temp = 35.0
cpu_carga = 0.0
estado_pausado = False
mensajes_log = []
offset_cinta = 0


def agregar_log(mensaje):
    mensajes_log.append(mensaje)


def crear_proceso():
    global contador_procesos
    rafaga_aleatoria = random.randint(3, 8)
    nombre_aleatorio = random.choice(NOMBRES_APPS)
    nuevo_proceso = Proceso(contador_procesos, rafaga_aleatoria, nombre_aleatorio)
    procesos_listos.append(nuevo_proceso)
    agregar_log(f"[IN] {nombre_aleatorio} (P{contador_procesos}) > T={tiempo_sistema}")
    contador_procesos += 1


# ==========================================
# 2. MOTOR PRINCIPAL
# ==========================================
def iniciar_simulacion():
    global proceso_actual, quantum_restante, estado_pausado
    global cpu_temp, cpu_carga, tiempo_sistema, offset_cinta, contador_procesos

    pygame.init()
    pantalla = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
    pygame.display.set_caption("Round Robin ARCADE EDITION")
    reloj = pygame.time.Clock()

    fuente_titulo = pygame.font.SysFont("courier new", 28, bold=True)
    fuente_normal = pygame.font.SysFont("courier new", 18, bold=True)
    fuente_btn = pygame.font.SysFont("courier new", 16, bold=True)  # Fuente para los 4 botones
    fuente_metricas = pygame.font.SysFont("courier new", 18, bold=True)
    fuente_logs = pygame.font.SysFont("courier new", 14, bold=True)
    fuente_cpu_p = pygame.font.SysFont("courier new", 50, bold=True)
    fuente_cpu_n = pygame.font.SysFont("courier new", 22, bold=True)
    fuente_reloj = pygame.font.SysFont("courier new", 35, bold=True)

    for _ in range(4): crear_proceso()

    frames_contador = 0
    FRAMES_POR_UNIDAD = 45

    ejecutando = True
    while ejecutando:
        ancho, alto = pantalla.get_size()
        pos_raton = pygame.mouse.get_pos()
        clic = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                clic = True
            if evento.type == pygame.VIDEORESIZE:
                pantalla = pygame.display.set_mode((evento.w, evento.h), pygame.RESIZABLE)

        pantalla.fill(C_FONDO)

        # Animación de la cinta
        if not estado_pausado:
            offset_cinta = (offset_cinta - 1) % 40

        # ---------------------------------------------------------
        # LÓGICA DEL DESPACHADOR (ROUND ROBIN)
        # ---------------------------------------------------------
        if not estado_pausado:
            frames_contador += 1
            if frames_contador >= FRAMES_POR_UNIDAD:
                frames_contador = 0
                tiempo_sistema += 1

                for p in procesos_listos:
                    p.tiempo_espera += 1

                if proceso_actual is not None:
                    proceso_actual.rafaga_restante -= 1
                    quantum_restante -= 1

                    if proceso_actual.rafaga_restante == 0:
                        agregar_log(f"[WIN] {proceso_actual.nombre} COMPLETO (Espera: {proceso_actual.tiempo_espera}s)")
                        procesos_terminados.append(proceso_actual)
                        proceso_actual = None

                    elif quantum_restante == 0:
                        agregar_log(f"[K.O] {proceso_actual.nombre} EXPULSADO (T={tiempo_sistema})")
                        procesos_listos.append(proceso_actual)
                        proceso_actual = None

            if proceso_actual is None and len(procesos_listos) > 0:
                proceso_actual = procesos_listos.pop(0)
                quantum_restante = QUANTUM_MAX
                agregar_log(f"[FIGHT] {proceso_actual.nombre} ENTRA A LA MAQUINA")

        # Hardware simulation
        if not estado_pausado:
            if proceso_actual is not None:
                cpu_carga = random.uniform(85.0, 100.0)
                cpu_temp = min(88.0, cpu_temp + 0.15)
            else:
                cpu_carga = max(0.0, random.uniform(0.0, 5.0))
                cpu_temp = max(35.0, cpu_temp - 0.3)
        else:
            cpu_carga = 0.0
            cpu_temp = max(35.0, cpu_temp - 0.3)

        # ---------------------------------------------------------
        # DIBUJO DE LA INTERFAZ ARCADE
        # ---------------------------------------------------------

        txt_reloj = fuente_reloj.render(f"SCORE(T): {tiempo_sistema:04d}", True, C_QUANTUM)
        pantalla.blit(txt_reloj, (ancho // 2 - txt_reloj.get_width() // 2, 20))

        # PANEL 1: SPAWN POINT (Cinta Transportadora)
        w_panel_izq = int(ancho * 0.25)
        pygame.draw.rect(pantalla, C_PANEL, (20, 60, w_panel_izq, alto - 210))
        pygame.draw.rect(pantalla, (0, 0, 0), (20, 60, w_panel_izq, alto - 210), 6)

        pygame.draw.rect(pantalla, (25, 25, 30), (26, 120, w_panel_izq - 12, alto - 276))
        for y in range(120 + offset_cinta, alto - 150, 40):
            if y > 120 and y < alto - 160:
                pygame.draw.line(pantalla, (10, 10, 15), (26, y), (14 + w_panel_izq, y), 8)

        pygame.draw.rect(pantalla, (0, 0, 0), (20, 60, w_panel_izq, 50))
        pantalla.blit(fuente_titulo.render("SPAWN POINT", True, C_TEXTO), (35, 70))

        for i, proc in enumerate(procesos_listos):
            y_proc = 140 + (i * 60)
            if y_proc < alto - 200:
                pygame.draw.rect(pantalla, proc.color, (35, y_proc, w_panel_izq - 30, 45))
                pygame.draw.rect(pantalla, (0, 0, 0), (35, y_proc, w_panel_izq - 30, 45), 4)

                txt = fuente_normal.render(f"{proc.nombre} (HP:{proc.rafaga_restante})", True, C_TEXTO_DARK)
                pantalla.blit(txt, (45, y_proc + 12))
                txt_wait = fuente_logs.render(f"W:{proc.tiempo_espera}s", True, (0, 0, 0))
                pantalla.blit(txt_wait, (w_panel_izq - 50, y_proc + 15))

        # PANEL 2: THE MACHINE (CPU)
        x_cpu = 40 + w_panel_izq
        w_cpu = int(ancho * 0.45)
        pygame.draw.rect(pantalla, C_PANEL, (x_cpu, 60, w_cpu, alto - 160))
        pygame.draw.rect(pantalla, (0, 0, 0), (x_cpu, 60, w_cpu, alto - 160), 6)

        pygame.draw.rect(pantalla, (0, 0, 0), (x_cpu, 60, w_cpu, 50))
        pantalla.blit(fuente_titulo.render("THE CORE (CPU)", True, C_DESTACADO), (x_cpu + 20, 70))

        # --- MÉTRICAS HARDWARE ARCADE ---
        x_metrics = x_cpu + w_cpu - 220
        pantalla.blit(fuente_metricas.render(f"LOAD:{int(cpu_carga):03d}%", True, C_TEXTO), (x_metrics, 75))
        pygame.draw.rect(pantalla, (0, 0, 0), (x_metrics + 90, 78, 100, 15))
        pygame.draw.rect(pantalla, (0, 255, 255), (x_metrics + 90, 78, int(cpu_carga), 15))

        color_temp = C_DESTACADO
        if cpu_temp > 75:
            color_temp = C_ALERTA
        elif cpu_temp > 60:
            color_temp = C_QUANTUM

        pantalla.blit(fuente_metricas.render(f"TEMP:{int(cpu_temp):03d}C", True, C_TEXTO), (x_metrics, 105))
        pygame.draw.rect(pantalla, (0, 0, 0), (x_metrics + 90, 108, 100, 15))
        pygame.draw.rect(pantalla, color_temp, (x_metrics + 90, 108, min(100, int(cpu_temp)), 15))

        # --- LA MÁQUINA ARCADE (CENTRO) ---
        centro_x_cpu = x_cpu + w_cpu // 2
        y_maq = 170
        pygame.draw.rect(pantalla, (60, 60, 70), (centro_x_cpu - 140, y_maq, 280, 240))
        pygame.draw.rect(pantalla, (0, 0, 0), (centro_x_cpu - 140, y_maq, 280, 240), 6)

        for i in range(0, 280, 20):
            pygame.draw.rect(pantalla, C_QUANTUM, (centro_x_cpu - 140 + i, y_maq, 10, 15))
            pygame.draw.rect(pantalla, (0, 0, 0), (centro_x_cpu - 140 + i + 10, y_maq, 10, 15))
        pygame.draw.rect(pantalla, (0, 0, 0), (centro_x_cpu - 140, y_maq + 15, 280, 4))

        if proceso_actual:
            rect_proc_cpu = (centro_x_cpu - 110, y_maq + 35, 220, 100)
            pygame.draw.rect(pantalla, proceso_actual.color, rect_proc_cpu)
            pygame.draw.rect(pantalla, (0, 0, 0), rect_proc_cpu, 4)

            p_text = fuente_cpu_p.render(f"P{proceso_actual.pid}", True, C_TEXTO_DARK)
            pantalla.blit(p_text, (centro_x_cpu - p_text.get_width() // 2, y_maq + 40))

            n_text = fuente_cpu_n.render(f"[{proceso_actual.nombre}]", True, C_TEXTO_DARK)
            pantalla.blit(n_text, (centro_x_cpu - n_text.get_width() // 2, y_maq + 90))

            pantalla.blit(fuente_normal.render("QUANTUM HP:", True, C_QUANTUM), (centro_x_cpu - 120, y_maq + 160))
            pygame.draw.rect(pantalla, (100, 0, 0), (centro_x_cpu - 120, y_maq + 180, 240, 30))

            w_quantum = int((quantum_restante / QUANTUM_MAX) * 240)
            c_quant = C_DESTACADO if quantum_restante > 1 else C_ALERTA
            pygame.draw.rect(pantalla, c_quant, (centro_x_cpu - 120, y_maq + 180, w_quantum, 30))
            pygame.draw.rect(pantalla, (0, 0, 0), (centro_x_cpu - 120, y_maq + 180, 240, 30), 4)

            pantalla.blit(
                fuente_normal.render(f"RÁFAGA RESTANTE: {proceso_actual.rafaga_restante}/{proceso_actual.rafaga_total}",
                                     True, C_TEXTO), (x_cpu + 20, 440))
            pygame.draw.rect(pantalla, (0, 0, 0), (x_cpu + 20, 465, w_cpu - 40, 25))
            ancho_barra = int((proceso_actual.rafaga_restante / proceso_actual.rafaga_total) * (w_cpu - 40))
            pygame.draw.rect(pantalla, (0, 150, 255), (x_cpu + 20, 465, ancho_barra, 25))
            pygame.draw.rect(pantalla, (0, 0, 0), (x_cpu + 20, 465, w_cpu - 40, 25), 4)
        else:
            txt_idle = fuente_titulo.render("INSERT COIN...", True, (100, 100, 100))
            pantalla.blit(txt_idle, (centro_x_cpu - 120, y_maq + 100))

        # PANEL 3: SCOREBOARD
        x_term = 60 + w_panel_izq + w_cpu
        w_term = ancho - x_term - 20
        pygame.draw.rect(pantalla, C_PANEL, (x_term, 60, w_term, alto - 160))
        pygame.draw.rect(pantalla, (0, 0, 0), (x_term, 60, w_term, alto - 160), 6)

        pygame.draw.rect(pantalla, (0, 0, 0), (x_term, 60, w_term, 50))
        pantalla.blit(fuente_titulo.render("SCOREBOARD", True, C_TEXTO), (x_term + 20, 70))

        para_mostrar = procesos_terminados[-8:]
        for i, proc in enumerate(para_mostrar):
            y_proc = 140 + (i * 60)
            pygame.draw.rect(pantalla, proc.color, (x_term + 20, y_proc, w_term - 40, 45))
            pygame.draw.rect(pantalla, (0, 0, 0), (x_term + 20, y_proc, w_term - 40, 45), 4)

            txt = fuente_normal.render(f"{proc.nombre}", True, C_TEXTO_DARK)
            pantalla.blit(txt, (x_term + 35, y_proc + 5))
            txt_w = fuente_logs.render(f"WAIT: {proc.tiempo_espera}s", True, (0, 0, 0))
            pantalla.blit(txt_w, (x_term + 35, y_proc + 25))

        # LINEA DE RETORNO (RESPAWN)
        ruta_respawn = [(centro_x_cpu, alto - 100), (centro_x_cpu, alto - 40),
                        (20 + w_panel_izq // 2, alto - 40), (20 + w_panel_izq // 2, alto - 100)]
        pygame.draw.lines(pantalla, C_ALERTA, False, ruta_respawn, 8)
        pygame.draw.lines(pantalla, (255, 150, 200), False, ruta_respawn, 2)
        pantalla.blit(fuente_normal.render("<<< RUTA DE EXPROPIACIÓN (RESPAWN) <<<", True, C_ALERTA),
                      (x_cpu + 50, alto - 75))

        # CAJA DE LOGS
        log_y = alto - 90
        pygame.draw.rect(pantalla, (0, 0, 0), (x_cpu, log_y, w_cpu, 80))
        pygame.draw.rect(pantalla, C_DESTACADO, (x_cpu, log_y, w_cpu, 80), 3)

        while len(mensajes_log) > 3: mensajes_log.pop(0)
        for i, msj in enumerate(mensajes_log):
            c_msg = C_DESTACADO if "[WIN]" in msj else C_ALERTA if ("[K.O]" in msj or "[FATAL]" in msj) else C_TEXTO
            pantalla.blit(fuente_logs.render(msj, True, c_msg), (x_cpu + 10, log_y + 10 + (i * 20)))

        # ==========================================
        # PANEL DE CONTROL (4 BOTONES ABAJO A LA IZQUIERDA)
        # ==========================================
        w_btn = (w_panel_izq // 2) - 5
        r_add = pygame.Rect(20, alto - 135, w_btn, 45)
        r_pause = pygame.Rect(20 + w_btn + 10, alto - 135, w_btn, 45)
        r_kill = pygame.Rect(20, alto - 75, w_btn, 45)
        r_reboot = pygame.Rect(20 + w_btn + 10, alto - 75, w_btn, 45)

        # 1. START APP
        pygame.draw.rect(pantalla, C_DESTACADO, r_add)
        pygame.draw.rect(pantalla, (0, 0, 0), r_add, 4)
        txt_add = fuente_btn.render("START APP", True, (0, 0, 0))
        pantalla.blit(txt_add, (r_add.x + r_add.width // 2 - txt_add.get_width() // 2, r_add.y + 15))

        # 2. PAUSE / RESUME
        c_pause = C_ALERTA if estado_pausado else C_QUANTUM
        pygame.draw.rect(pantalla, c_pause, r_pause)
        pygame.draw.rect(pantalla, (0, 0, 0), r_pause, 4)
        txt_pause = fuente_btn.render("RESUME" if estado_pausado else "PAUSE", True, (0, 0, 0))
        pantalla.blit(txt_pause, (r_pause.x + r_pause.width // 2 - txt_pause.get_width() // 2, r_pause.y + 15))

        # 3. KILL APP
        pygame.draw.rect(pantalla, C_ALERTA, r_kill)
        pygame.draw.rect(pantalla, (0, 0, 0), r_kill, 4)
        txt_kill = fuente_btn.render("KILL APP", True, (255, 255, 255))
        pantalla.blit(txt_kill, (r_kill.x + r_kill.width // 2 - txt_kill.get_width() // 2, r_kill.y + 15))

        # 4. REBOOT
        pygame.draw.rect(pantalla, (100, 150, 255), r_reboot)
        pygame.draw.rect(pantalla, (0, 0, 0), r_reboot, 4)
        txt_reboot = fuente_btn.render("REBOOT", True, (255, 255, 255))
        pantalla.blit(txt_reboot, (r_reboot.x + r_reboot.width // 2 - txt_reboot.get_width() // 2, r_reboot.y + 15))

        # ==========================================
        # MANEJO DE CLICS
        # ==========================================
        if clic:
            if r_add.collidepoint(pos_raton):
                crear_proceso()

            elif r_pause.collidepoint(pos_raton):
                estado_pausado = not estado_pausado

            elif r_kill.collidepoint(pos_raton):
                if proceso_actual:
                    agregar_log(f"[FATAL] {proceso_actual.nombre} ANIQUILADO")
                    proceso_actual = None
                    quantum_restante = 0  # Fuerza a la CPU a jalar el siguiente de la fila

            elif r_reboot.collidepoint(pos_raton):
                procesos_listos.clear()
                procesos_terminados.clear()
                proceso_actual = None
                tiempo_sistema = 0
                contador_procesos = 1
                cpu_temp = 35.0
                cpu_carga = 0.0
                mensajes_log.clear()
                agregar_log("[SYS] SYSTEM REBOOT EXITOSO")

        pygame.display.flip()
        reloj.tick(60)


if __name__ == "__main__":
    iniciar_simulacion()