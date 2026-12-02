import cv2
import numpy as np
import os
import random
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'juego.settings')

django.setup()

PATH = os.path.dirname(os.path.abspath(__file__))

from backend.models import Personaje as PersonajeDB
from backend.generar_imagen.Personaje import Personaje


def hay_colision(xA, yA, anchoA, altoA, xB, yB, anchoB, altoB):
    solapan_en_x = (xA < xB + anchoB) and (xB < xA + anchoA)
    solapan_en_y = (yA < yB + altoB) and (yB < yA + altoA)
    return solapan_en_x and solapan_en_y


W = 1000
H = 500
TAMANO_JUGADOR = (55, 55)
NOMBRE_VENTANA = "Juevo v1"

# Cord botn cerrar
BTN_X1, BTN_Y1 = 10, 10
BTN_X2, BTN_Y2 = 110, 50

MUROS = [
    (180, 0, 20, 380),
    (100, 230, 80, 20),
    (380, 120, 20, 380),
    (200, 250, 80, 20),
    (300, 130, 80, 20),
    (580, 0, 20, 380),
    (500, 150, 80, 20),
    (400, 280, 80, 20),
    (780, 180, 20, 320),
    (600, 310, 80, 20),
    (700, 190, 80, 20),
    (800, 260, 100, 20),
    (800, 0, 200, 60),
]

X_INICIO, Y_INICIO = 25, 80
TX_INICIO, TY_INICIO = 890, 400

salir_juego = False


def click_boton_salir(event, mx, my, flags, param):
    global salir_juego
    if event == cv2.EVENT_LBUTTONDOWN:
        if BTN_X1 <= mx <= BTN_X2 and BTN_Y1 <= my <= BTN_Y2:
            print("Se cerro el juevo")
            salir_juego = True


def choca_con_muros(px, py, ancho, alto, muros):
    for mx, my, mw, mh in muros:
        if hay_colision(px, py, ancho, alto, mx, my, mw, mh):
            return True

    choca_boton = hay_colision(
        px, py, ancho, alto,
        BTN_X1, BTN_Y1, BTN_X2 - BTN_X1, BTN_Y2 - BTN_Y1,
    )
    return choca_boton


def generar_posicion_random(ancho_p, alto_p, tx, ty, ancho_t, alto_t):
    # restamos el ancho y alto de la imagen pa que no se salga de los bordes ni tire error en de cv2
    max_x = W - ancho_p
    max_y = H - alto_p

    while True:
        rand_x = random.randint(0, max_x)
        rand_y = random.randint(0, max_y)

        # cuidamos que no aparesca pegado en la linea verde, 
        choca_muro = choca_con_muros(rand_x, rand_y, ancho_p, alto_p, MUROS)
        choca_tesoro = hay_colision(rand_x, rand_y, ancho_p, alto_p, tx, ty, ancho_t, alto_t)
        if not choca_muro and not choca_tesoro:
            return rand_x, rand_y


p = PersonajeDB.objects.filter(seleccionado=True).first() or PersonajeDB.objects.first()
if p is None:
    raise RuntimeError("No hay personajes en la base de datos. Corre: python manage.py seed_personajes")


ruta_imagen = p.imagen.path if os.path.exists(p.imagen.path) else (PATH + p.imagen.url)
personaje = cv2.imread(ruta_imagen)
if personaje is None:
    personaje = cv2.imread(os.path.join(PATH, str(p.imagen)))


personaje = cv2.resize(personaje, TAMANO_JUGADOR)

tesoro = cv2.imread(os.path.join(PATH, "tesoro.jpg"))
tesoro = cv2.resize(tesoro, (55, 55))

# Inicio tesoro
tx, ty = TX_INICIO, TY_INICIO

# aseguramos que la posicion inicial este dentro de los limites de la ventana pa que no se bugee
ancho_p, alto_p = personaje.shape[1], personaje.shape[0]
p.x, p.y = X_INICIO, Y_INICIO
if choca_con_muros(p.x, p.y, ancho_p, alto_p, MUROS):
    p.x, p.y = generar_posicion_random(ancho_p, alto_p, tx, ty, tesoro.shape[1], tesoro.shape[0])
mi_personaje = Personaje(p)
x, y = p.x, p.y
print(f"Jugando con {p.nombre} en posicion inicial:", x, y)

tesoros_encontrados = 0
mensaje_turnos = 0

cv2.namedWindow(NOMBRE_VENTANA)
cv2.setMouseCallback(NOMBRE_VENTANA, click_boton_salir)

while True:
    img = np.full((H, W, 3), 255, dtype=np.uint8)

    for mx, my, mw, mh in MUROS:
        cv2.rectangle(img, (mx, my), (mx + mw - 1, my + mh - 1), (60, 160, 60), -1)
        cv2.rectangle(img, (mx, my), (mx + mw - 1, my + mh - 1), (0, 0, 0), 1)

    img[ty:ty+tesoro.shape[0], tx:tx+tesoro.shape[1]] = tesoro

    img[y:y+personaje.shape[0], x:x+personaje.shape[1]] = personaje

    #dibujamos el boton pa salir arriba 
    cv2.rectangle(img, (BTN_X1, BTN_Y1), (BTN_X2, BTN_Y2), (40, 40, 220), -1)  
    cv2.rectangle(img, (BTN_X1, BTN_Y1), (BTN_X2, BTN_Y2), (0, 0, 0), 2)       
    cv2.putText(img, "X Salir", (BTN_X1 + 12, BTN_Y1 + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.rectangle(img, (800, 0), (999, 59), (50, 50, 50), -1)
    cv2.putText(img, f"Tesoros: {tesoros_encontrados}", (812, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    if mensaje_turnos > 0:
        cv2.putText(img, "Tesoro encontrado!", (812, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 220, 255), 1)
        mensaje_turnos = mensaje_turnos - 1
    else:
        cv2.putText(img, "Busca el tesoro (R)", (812, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    cv2.imshow(NOMBRE_VENTANA, img)

    key = 255
    for _ in range(40):
        k = cv2.waitKey(50) & 0xFF
        if salir_juego:
            break
        if k != 255:
            key = k
            break

    if salir_juego or key == ord("q"):
        break

    if key == ord("r") or key == ord("R"):
        print("Se reinicio el laberinto")
        x, y = X_INICIO, Y_INICIO
        tx, ty = TX_INICIO, TY_INICIO
        mi_personaje.x, mi_personaje.y = x, y
        mensaje_turnos = 0
        p.x = x
        p.y = y
        p.save()
        continue

    x_ant, y_ant = x, y
    nuevo_x, nuevo_y = mi_personaje.movimiento_personaje(key)

    # mantenemos al personaje dentro de los bordes de la ventana pa no romper los indices de img
    nuevo_x = max(0, min(nuevo_x, W - personaje.shape[1]))
    nuevo_y = max(0, min(nuevo_y, H - personaje.shape[0]))

    if choca_con_muros(nuevo_x, nuevo_y, personaje.shape[1], personaje.shape[0], MUROS):
        print("Colision con muro")
        mi_personaje.x, mi_personaje.y = x_ant, y_ant
        continue

    x, y = nuevo_x, nuevo_y
    mi_personaje.x, mi_personaje.y = x, y

    #si choca con el tesoro reaparece en un punto random (x, y) dentro de la ventana
    if hay_colision(x, y, personaje.shape[1], personaje.shape[0], tx, ty, tesoro.shape[1], tesoro.shape[0]):
        print("Colision con tesoro!")
        tesoros_encontrados = tesoros_encontrados + 1
        mensaje_turnos = 3
        tx, ty = generar_posicion_random(
            tesoro.shape[1], tesoro.shape[0],
            x, y, personaje.shape[1], personaje.shape[0],
        )

    p.x = x
    p.y = y
    p.save()

cv2.destroyAllWindows()
sys.exit(0)
