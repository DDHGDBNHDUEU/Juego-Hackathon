import pygame
import random
import sys
import os

# --- Configuración general ---
ANCHO, ALTO = 800, 600
FPS = 60
COLOR_FONDO = (10, 10, 30)
COOLDOWN_DISPARO = 300  # ms entre disparos

# Inicialización de Pygame
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# --- Carpetas (ajusta si tienes carpetas separadas) ---
CARPETA_IMAGENES = "imagenes"
CARPETA_SONIDOS = "sonidos"

# --- Rutas de archivos ---
RUTA_NAVE = os.path.join(CARPETA_IMAGENES, "nave.png")
RUTA_GAS = os.path.join(CARPETA_IMAGENES, "gas.png")
RUTA_BALA = os.path.join(CARPETA_IMAGENES, "bala.png")
RUTA_FONDO = os.path.join(CARPETA_IMAGENES, "fondo.png")
RUTA_EXP = os.path.join(CARPETA_IMAGENES, "explosion.png")

RUTA_DISPARO = os.path.join(CARPETA_SONIDOS, "disparo.mp3")
RUTA_EXPLOSION = os.path.join(CARPETA_SONIDOS, "explosion.wav")
RUTA_GAMEOVER = os.path.join(CARPETA_SONIDOS, "gameover.wav")
RUTA_MUSICA = os.path.join(CARPETA_SONIDOS, "fondo.mp3")

# --- Funciones para cargar recursos ---
def cargar_imagen(ruta, tamaño=None):
    try:
        img = pygame.image.load(ruta).convert_alpha()
        if tamaño:
            img = pygame.transform.scale(img, tamaño)
        return img
    except:
        print(f"⚠️ No se pudo cargar la imagen: {ruta}")
        return None

def cargar_sonido(ruta):
    try:
        return pygame.mixer.Sound(ruta)
    except:
        print(f"⚠️ No se pudo cargar el sonido: {ruta}")
        return None

# --- Cargar imágenes ---
fondo = cargar_imagen(RUTA_FONDO, (ANCHO, ALTO))
nave_img = cargar_imagen(RUTA_NAVE, (60, 60))
bala_img = cargar_imagen(RUTA_BALA, (10, 20))
gas_img = cargar_imagen(RUTA_GAS, (50, 50))
exp_img = cargar_imagen(RUTA_EXP, (60, 60))

# --- Cargar sonidos ---
snd_disparo = cargar_sonido(RUTA_DISPARO)
snd_explosion = cargar_sonido(RUTA_EXPLOSION)
snd_gameover = cargar_sonido(RUTA_GAMEOVER)

# --- Música de fondo ---
if os.path.exists(RUTA_MUSICA):
    pygame.mixer.music.load(RUTA_MUSICA)
    pygame.mixer.music.play(-1)

# --- Pantalla ---
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("🚀 Nave contra el Monóxido de Carbono")
clock = pygame.time.Clock()

# --- Clases ---
class Nave:
    def __init__(self):
        self.x = ANCHO // 2 - 30
        self.y = ALTO - 80
        self.vel = 7
        self.ultimo_disparo = 0

    def mover(self, teclas):
        if teclas[pygame.K_LEFT] and self.x > 0:
            self.x -= self.vel
        if teclas[pygame.K_RIGHT] and self.x < ANCHO - 60:
            self.x += self.vel

    def disparar(self, balas):
        ahora = pygame.time.get_ticks()
        if ahora - self.ultimo_disparo > COOLDOWN_DISPARO:
            balas.append(Bala(self.x + 27, self.y))
            self.ultimo_disparo = ahora
            if snd_disparo:
                snd_disparo.play()

    def dibujar(self):
        if nave_img:
            pantalla.blit(nave_img, (self.x, self.y))
        else:
            pygame.draw.polygon(pantalla, (0, 200, 255),
                                [(self.x+30, self.y), (self.x, self.y+60), (self.x+60, self.y+60)])

class Bala:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vel = -10

    def mover(self):
        self.y += self.vel
        return self.y > -20

    def dibujar(self):
        if bala_img:
            pantalla.blit(bala_img, (self.x, self.y))
        else:
            pygame.draw.rect(pantalla, (255, 255, 0), (self.x, self.y, 5, 15))

class Gas:
    def __init__(self):
        self.x = random.randint(0, ANCHO - 50)
        self.y = -60
        self.vel = random.randint(3, 6)

    def mover(self):
        self.y += self.vel
        return self.y < ALTO + 50

    def dibujar(self):
        if gas_img:
            pantalla.blit(gas_img, (self.x, self.y))
        else:
            pygame.draw.circle(pantalla, (200, 80, 80), (self.x+25, self.y+25), 25)

class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = 15

    def dibujar(self):
        if exp_img:
            pantalla.blit(exp_img, (self.x, self.y))
        else:
            pygame.draw.circle(pantalla, (255, 150, 0), (self.x+25, self.y+25), 30)
        self.timer -= 1
        return self.timer > 0

# --- Funciones auxiliares ---
def mostrar_texto(texto, tamaño, y, color=(255, 255, 255)):
    fuente = pygame.font.SysFont("arial", tamaño, True)
    render = fuente.render(texto, True, color)
    pantalla.blit(render, (ANCHO//2 - render.get_width()//2, y))

# --- Pantalla de inicio ---
def pantalla_inicio():
    esperando = True
    while esperando:
        pantalla.fill(COLOR_FONDO)
        mostrar_texto("🚀 Nave contra el Monóxido de Carbono 🚀", 40, 180)
        mostrar_texto("Presiona ENTER para comenzar", 28, 300)
        mostrar_texto("← → para moverte, ESPACIO para disparar", 22, 380)
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                esperando = False

# --- Juego principal ---
def main():
    nave = Nave()
    balas, gases, explosiones = [], [], []
    vidas = 3
    puntaje = 0
    spawn_timer = 0
    dificultad = 40
    game_over = False

    while True:
        clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()

        teclas = pygame.key.get_pressed()

        if not game_over:
            nave.mover(teclas)
            if teclas[pygame.K_SPACE]:
                nave.disparar(balas)

            # Spawnear gases
            spawn_timer += 1
            if spawn_timer > dificultad:
                gases.append(Gas())
                spawn_timer = 0
                if dificultad > 15:
                    dificultad -= 0.2  # aumenta dificultad

            # Mover balas y gases
            balas = [b for b in balas if b.mover()]
            gases = [g for g in gases if g.mover()]
            explosiones = [ex for ex in explosiones if ex.dibujar()]

            # Colisiones
            nave_rect = pygame.Rect(nave.x, nave.y, 60, 60)
            for g in gases[:]:
                gas_rect = pygame.Rect(g.x, g.y, 50, 50)
                if nave_rect.colliderect(gas_rect):
                    vidas -= 1
                    gases.remove(g)
                    explosiones.append(Explosion(g.x, g.y))
                    if snd_explosion: snd_explosion.play()
                    if vidas <= 0:
                        game_over = True
                        if snd_gameover: snd_gameover.play()
                        break
                for b in balas[:]:
                    bala_rect = pygame.Rect(b.x, b.y, 10, 20)
                    if bala_rect.colliderect(gas_rect):
                        puntaje += 10
                        balas.remove(b)
                        gases.remove(g)
                        explosiones.append(Explosion(g.x, g.y))
                        if snd_explosion: snd_explosion.play()
                        break

        else:
            if teclas[pygame.K_RETURN]:
                return main()

        # Dibujar pantalla
        if fondo:
            pantalla.blit(fondo, (0, 0))
        else:
            pantalla.fill(COLOR_FONDO)

        nave.dibujar()
        for b in balas: b.dibujar()
        for g in gases: g.dibujar()
        for ex in explosiones: ex.dibujar()

        fuente = pygame.font.SysFont("arial", 24)
        texto = fuente.render(f"Vidas: {vidas}  Puntos: {puntaje}", True, (255, 255, 255))
        pantalla.blit(texto, (10, 10))

        if game_over:
            mostrar_texto("💀 GAME OVER 💀", 50, 250, (255, 100, 100))
            mostrar_texto("Presiona ENTER para reiniciar", 28, 320)

        pygame.display.flip()

# --- Iniciar el juego ---
if __name__ == "__main__":
    # Comprobar archivos
    for ruta in [RUTA_NAVE, RUTA_GAS, RUTA_BALA, RUTA_FONDO, RUTA_EXP,
                 RUTA_DISPARO, RUTA_EXPLOSION, RUTA_GAMEOVER]:
        if not os.path.exists(ruta):
            print("⚠️ Archivo no encontrado:", ruta)
    pantalla_inicio()
    main()
