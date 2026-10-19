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
TAMANO_JUGADOR = (100, 100)
NOMBRE_VENTANA = "Juevo v1"

# Cord botn cerrar
BTN_X1, BTN_Y1 = 10, 10
BTN_X2, BTN_Y2 = 110, 50

salir_juego = False


def click_boton_salir(event, mx, my, flags, param):
    global salir_juego
    if event == cv2.EVENT_LBUTTONDOWN:
        if BTN_X1 <= mx <= BTN_X2 and BTN_Y1 <= my <= BTN_Y2:
            print("Se cerro el juevo")
            salir_juego = True


def generar_posicion_random(ancho_p, alto_p, tx, ty, ancho_t, alto_t):
    # restamos el ancho y alto de la imagen pa que no se salga de los bordes ni tire error en de cv2
    max_x = W - ancho_p
    max_y = H - alto_p

    while True:
        rand_x = random.randint(0, max_x)
        rand_y = random.randint(0, max_y)

        # cuidamos que no aparesca pegado en la linea verde, 
        choca_linea = hay_colision(rand_x, rand_y, ancho_p, alto_p, 300, 227, 5, 200)
        choca_tesoro = hay_colision(rand_x, rand_y, ancho_p, alto_p, tx, ty, ancho_t, alto_t)
        choca_boton = hay_colision(
            rand_x, rand_y, ancho_p, alto_p,
            BTN_X1, BTN_Y1, BTN_X2 - BTN_X1, BTN_Y2 - BTN_Y1,
        )
        if not choca_linea and not choca_tesoro and not choca_boton:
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
tesoro = cv2.resize(tesoro, (100, 100))

# Inicio tesoro
tx, ty = 600, 250

# aseguramos que la posicion inicial este dentro de los limites de la ventana pa que no se bugee
ancho_p, alto_p = personaje.shape[1], personaje.shape[0]
p.x = max(0, min(p.x, W - ancho_p))
p.y = max(0, min(p.y, H - alto_p))
mi_personaje = Personaje(p)
x, y = p.x, p.y
print(f"Jugando con {p.nombre} en posicion inicial:", x, y)

cv2.namedWindow(NOMBRE_VENTANA)
cv2.setMouseCallback(NOMBRE_VENTANA, click_boton_salir)

while True:
    img = np.full((H, W, 3), 255, dtype=np.uint8)

    cv2.line(img, (300, 227), (300, 400), (100, 200, 100), 5)
    img[y:y+personaje.shape[0], x:x+personaje.shape[1]] = personaje

    img[ty:ty+tesoro.shape[0], tx:tx+tesoro.shape[1]] = tesoro

    #dibujamos el boton pa salir arriba 
    cv2.rectangle(img, (BTN_X1, BTN_Y1), (BTN_X2, BTN_Y2), (40, 40, 220), -1)  
    cv2.rectangle(img, (BTN_X1, BTN_Y1), (BTN_X2, BTN_Y2), (0, 0, 0), 2)       
    cv2.putText(img, "X Salir", (BTN_X1 + 12, BTN_Y1 + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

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

    x_ant, y_ant = x, y
    nuevo_x, nuevo_y = mi_personaje.movimiento_personaje(key)

    # mantenemos al personaje dentro de los bordes de la ventana pa no romper los indices de img
    nuevo_x = max(0, min(nuevo_x, W - personaje.shape[1]))
    nuevo_y = max(0, min(nuevo_y, H - personaje.shape[0]))

    if hay_colision(nuevo_x, nuevo_y, personaje.shape[1], personaje.shape[0], 300, 227, 5, 200):
        print("Colision con la linea")
        mi_personaje.x, mi_personaje.y = x_ant, y_ant
        continue

    x, y = nuevo_x, nuevo_y
    mi_personaje.x, mi_personaje.y = x, y

    #si choca con el tesoro reaparece en un punto random (x, y) dentro de la ventana
    if hay_colision(x, y, personaje.shape[1], personaje.shape[0], tx, ty, tesoro.shape[1], tesoro.shape[0]):
        print("Colision con tesoro!")
        x, y = generar_posicion_random(
            personaje.shape[1], personaje.shape[0],
            tx, ty, tesoro.shape[1], tesoro.shape[0],
        )
        mi_personaje.x, mi_personaje.y = x, y

    p.x = x
    p.y = y
    p.save()

cv2.destroyAllWindows()
sys.exit(0)