import pygame
import sys
import random

# ==========================================
# 1. CONFIGURACIÓN INICIAL
# ==========================================
# Colores 
C_FONDO = (25, 25, 35)
C_PANEL = (40, 40, 55)
C_TEXTO = (240, 240, 240)
C_DESTACADO = (0, 200, 150)
C_ALERTA = (255, 100, 100)
C_QUANTUM = (255, 180, 0)


class Proceso:
    def __init__(self, pid, rafaga):
        self.pid = pid
        self.rafaga_total = rafaga
        self.rafaga_restante = rafaga
        self.color = (random.randint(100, 250), random.randint(100, 250), random.randint(100, 250))


# Variables Globales del SO
QUANTUM_MAX = 3
procesos_listos = []
procesos_terminados = []
proceso_actual = None
quantum_restante = 0
contador_procesos = 1

# Variables de Hardware (NUEVO)
cpu_temp = 35.0  # Temperatura base
cpu_carga = 0.0  # Uso de CPU

# Control
estado_pausado = False
mensajes_log = []


def agregar_log(mensaje):
    mensajes_log.append(mensaje)


def crear_proceso():
    global contador_procesos
    rafaga_aleatoria = random.randint(3, 8)
    nuevo_proceso = Proceso(contador_procesos, rafaga_aleatoria)
    procesos_listos.append(nuevo_proceso)
    agregar_log(f"[+] P{contador_procesos} (Ráfaga: {rafaga_aleatoria}) entró a la cola.")
    contador_procesos += 1


# ==========================================
# 2. MOTOR PRINCIPAL
# ==========================================
def iniciar_simulacion():
    global proceso_actual, quantum_restante, estado_pausado
    global cpu_temp, cpu_carga  # Variables de hardware

    pygame.init()
    pantalla = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
    pygame.display.set_caption("Simulador Round Robin - Sistemas Operativos 1")
    reloj = pygame.time.Clock()

    fuente_titulo = pygame.font.SysFont("segoeui", 28, bold=True)
    fuente_normal = pygame.font.SysFont("segoeui", 22, bold=True)
    fuente_metricas = pygame.font.SysFont("consolas", 18, bold=True)
    fuente_logs = pygame.font.SysFont("consolas", 14)
    fuente_cpu = pygame.font.SysFont("segoeui", 50, bold=True)

    for _ in range(3): crear_proceso()

    frames_contador = 0
    FRAMES_POR_UNIDAD = 45  # Velocidad de simulación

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

        # ---------------------------------------------------------
        # LÓGICA DEL DESPACHADOR (ROUND ROBIN)
        # ---------------------------------------------------------
        if not estado_pausado:
            if proceso_actual is None and len(procesos_listos) > 0:
                proceso_actual = procesos_listos.pop(0)
                quantum_restante = QUANTUM_MAX
                agregar_log(f"[CPU] P{proceso_actual.pid} entra a ejecución.")
                frames_contador = 0

            if proceso_actual is not None:
                frames_contador += 1
                if frames_contador >= FRAMES_POR_UNIDAD:
                    proceso_actual.rafaga_restante -= 1
                    quantum_restante -= 1
                    frames_contador = 0

                    if proceso_actual.rafaga_restante == 0:
                        agregar_log(f"[OK] P{proceso_actual.pid} FINALIZADO.")
                        procesos_terminados.append(proceso_actual)
                        proceso_actual = None

                    elif quantum_restante == 0:
                        agregar_log(f"[TIMEOUT] P{proceso_actual.pid} expulsado. Vuelve a la cola.")
                        procesos_listos.append(proceso_actual)
                        proceso_actual = None

        # ---------------------------------------------------------
        # LÓGICA DE HARDWARE Y MÉTRICAS (NUEVO)
        # ---------------------------------------------------------
        if not estado_pausado:
            if proceso_actual is not None:
                # CPU Trabajando
                cpu_carga = random.uniform(85.0, 100.0)
                cpu_temp = min(88.0, cpu_temp + 0.15)  # Se calienta gradualmente
            else:
                # CPU en Reposo (Idle)
                cpu_carga = max(0.0, random.uniform(0.0, 5.0))
                cpu_temp = max(35.0, cpu_temp - 0.3)  # Se enfría más rápido de lo que calienta
        else:
            cpu_carga = 0.0
            cpu_temp = max(35.0, cpu_temp - 0.3)

        # ---------------------------------------------------------
        # INTERFAZ GRÁFICA ADAPTABLE
        # ---------------------------------------------------------

        # PANEL 1: COLA DE LISTOS
        w_panel_izq = int(ancho * 0.25)
        pygame.draw.rect(pantalla, C_PANEL, (20, 20, w_panel_izq, alto - 120), border_radius=15)
        pantalla.blit(fuente_titulo.render("COLA LISTOS", True, C_TEXTO), (40, 40))

        for i, proc in enumerate(procesos_listos):
            y_proc = 100 + (i * 60)
            if y_proc < alto - 150:
                pygame.draw.rect(pantalla, proc.color, (40, y_proc, w_panel_izq - 40, 45), border_radius=8)
                txt = fuente_normal.render(f"P{proc.pid} (Ráfaga: {proc.rafaga_restante})", True, (0, 0, 0))
                pantalla.blit(txt, (60, y_proc + 10))

        # PANEL 2: CPU (Centro)
        x_cpu = 40 + w_panel_izq
        w_cpu = int(ancho * 0.45)
        pygame.draw.rect(pantalla, C_PANEL, (x_cpu, 20, w_cpu, alto - 120), border_radius=15)

        txt_cpu = fuente_titulo.render("PROCESADOR (CPU)", True, C_DESTACADO)
        pantalla.blit(txt_cpu, (x_cpu + 20, 40))

        # --- DIBUJO DE MÉTRICAS (NUEVO) ---
        x_metrics = x_cpu + w_cpu - 220
        # Barra de Carga
        pantalla.blit(fuente_metricas.render(f"USO: {int(cpu_carga)}%", True, C_TEXTO), (x_metrics, 35))
        pygame.draw.rect(pantalla, (60, 60, 60), (x_metrics + 90, 38, 100, 15), border_radius=3)
        pygame.draw.rect(pantalla, (0, 150, 255), (x_metrics + 90, 38, int(cpu_carga), 15), border_radius=3)

        # Barra de Temperatura
        color_temp = C_DESTACADO  # Verde por defecto
        if cpu_temp > 75:
            color_temp = C_ALERTA  # Rojo si está muy caliente
        elif cpu_temp > 60:
            color_temp = C_QUANTUM  # Amarillo si está tibio

        pantalla.blit(fuente_metricas.render(f"TMP: {int(cpu_temp)}°C", True, C_TEXTO), (x_metrics, 65))
        pygame.draw.rect(pantalla, (60, 60, 60), (x_metrics + 90, 68, 100, 15), border_radius=3)
        # Escalar la barra de temp (max 100 grados = 100 pixeles de ancho)
        pygame.draw.rect(pantalla, color_temp, (x_metrics + 90, 68, min(100, int(cpu_temp)), 15), border_radius=3)
        # ----------------------------------

        if proceso_actual:
            rect_proc_cpu = (x_cpu + w_cpu // 2 - 100, 150, 200, 150)
            pygame.draw.rect(pantalla, proceso_actual.color, rect_proc_cpu, border_radius=15)

            p_text = fuente_cpu.render(f"P{proceso_actual.pid}", True, (0, 0, 0))
            pantalla.blit(p_text, (x_cpu + w_cpu // 2 - p_text.get_width() // 2, 200))

            pantalla.blit(fuente_normal.render("QUANTUM:", True, C_QUANTUM), (x_cpu + w_cpu // 2 - 100, 350))
            for q in range(QUANTUM_MAX):
                color_q = C_QUANTUM if q < quantum_restante else (80, 80, 80)
                pygame.draw.circle(pantalla, color_q, (x_cpu + w_cpu // 2 + 30 + (q * 30), 360), 10)

            pantalla.blit(
                fuente_normal.render(f"Ráfaga Restante: {proceso_actual.rafaga_restante}/{proceso_actual.rafaga_total}",
                                     True, C_TEXTO), (x_cpu + 20, 420))
            pygame.draw.rect(pantalla, (80, 80, 80), (x_cpu + 20, 455, w_cpu - 40, 25), border_radius=5)
            ancho_barra = int((proceso_actual.rafaga_restante / proceso_actual.rafaga_total) * (w_cpu - 40))
            pygame.draw.rect(pantalla, C_DESTACADO, (x_cpu + 20, 455, ancho_barra, 25), border_radius=5)
        else:
            txt_idle = fuente_titulo.render("ESPERANDO PROCESOS...", True, (100, 100, 100))
            pantalla.blit(txt_idle, (x_cpu + w_cpu // 2 - 150, 200))

        # PANEL 3: TERMINADOS
        x_term = 60 + w_panel_izq + w_cpu
        w_term = ancho - x_term - 20
        pygame.draw.rect(pantalla, C_PANEL, (x_term, 20, w_term, alto - 120), border_radius=15)
        pantalla.blit(fuente_titulo.render("TERMINADOS", True, C_TEXTO), (x_term + 20, 40))

        para_mostrar = procesos_terminados[-8:]
        for i, proc in enumerate(para_mostrar):
            y_proc = 100 + (i * 60)
            pygame.draw.rect(pantalla, (60, 60, 60), (x_term + 20, y_proc, w_term - 40, 45), border_radius=8)
            pygame.draw.rect(pantalla, proc.color, (x_term + 20, y_proc, w_term - 40, 45), 3, border_radius=8)
            txt = fuente_normal.render(f"P{proc.pid} completado", True, C_TEXTO)
            pantalla.blit(txt, (x_term + 40, y_proc + 10))

        # LINEA DE RETORNO
        pygame.draw.lines(pantalla, C_ALERTA, False,
                          [(x_cpu + w_cpu // 2, alto - 100), (x_cpu + w_cpu // 2, alto - 30),
                           (20 + w_panel_izq // 2, alto - 30), (20 + w_panel_izq // 2, alto - 100)], 4)

        # CAJA DE LOGS INFERIOR
        log_y = alto - 90
        pygame.draw.rect(pantalla, (15, 15, 20), (x_cpu, log_y, w_cpu, 80), border_radius=5)

        while len(mensajes_log) > 3: mensajes_log.pop(0)
        for i, msj in enumerate(mensajes_log):
            c_msg = C_DESTACADO if "[OK]" in msj else C_ALERTA if "[TIMEOUT]" in msj else C_TEXTO
            pantalla.blit(fuente_logs.render(msj, True, c_msg), (x_cpu + 10, log_y + 10 + (i * 20)))

        # BOTONES
        r_add = pygame.Rect(20, log_y, 160, 50)
        r_pause = pygame.Rect(200, log_y, 160, 50)

        pygame.draw.rect(pantalla, (34, 139, 34), r_add, border_radius=8)
        pantalla.blit(fuente_normal.render("+ PROCESO", True, C_TEXTO), (r_add.x + 25, r_add.y + 12))

        pygame.draw.rect(pantalla, (178, 34, 34) if estado_pausado else (70, 130, 180), r_pause, border_radius=8)
        pantalla.blit(fuente_normal.render("REANUDAR" if estado_pausado else "PAUSAR", True, C_TEXTO),
                      (r_pause.x + 35, r_pause.y + 12))

        if clic:
            if r_add.collidepoint(pos_raton):
                crear_proceso()
            elif r_pause.collidepoint(pos_raton):
                estado_pausado = not estado_pausado

        pygame.display.flip()
        reloj.tick(60)


if __name__ == "__main__":
    iniciar_simulacion()