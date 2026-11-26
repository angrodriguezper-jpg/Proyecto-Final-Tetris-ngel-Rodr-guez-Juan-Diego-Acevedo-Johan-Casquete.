import os      # Para limpiar la consola y mirar si ya existe el archivo de records
import time    # Para medir el tiempo de caida de las fichas y hacer pausas corticas
import random  # Para sacar fichas al azar
import msvcrt  # Para leer las teclas al instante sin tener que hundir Enter

# Medidas oficiales del tablero y nombre del archivo donde se guardan los puntajes
FILAS = 20
COLUMNAS = 10
ARCHIVO_RECORDS = "records_tetris.txt"

# Aqui guardamos las 7 fichas clasicas como matrices (listas dentro de listas).
# Los ceros son espacios vacios y los numeros del 1 al 7 son los bloques solidos.
PIEZAS = [
    [[1, 1, 1, 1]],             # El palo largo (I)
    [[2, 2],                    # El cuadrado (O)
     [2, 2]],
    [[0, 3, 0],                 # La T
     [3, 3, 3]],
    [[0, 4, 4],                 # La S
     [4, 4, 0]],
    [[5, 5, 0],                 # La Z
     [0, 5, 5]],
    [[6, 0, 0],                 # La J
     [6, 6, 6]],
    [[0, 0, 7],                 # La L
     [7, 7, 7]]
]


def limpiar_pantalla():
    # Borra lo que habia en la consola de Windows para volver a pintar el tablero limpio
    os.system("cls")


def leer_tecla():
    # kbhit() revisa si hundimos alguna tecla; si no hundimos nada devuelve vacio y el juego sigue
    if not msvcrt.kbhit():
        return ""

    # Captura la tecla que se acaba de hundir
    tecla = msvcrt.getch()

    # Las flechitas del teclado mandan primero un codigo raro (\x00 o \xe0)
    # y justo despues otro codigo que dice que flecha fue
    if tecla == b"\x00" or tecla == b"\xe0":
        flecha = msvcrt.getch()
        if flecha == b"H":
            return "ROTAR"      # Flecha arriba
        elif flecha == b"P":
            return "ABAJO"      # Flecha abajo
        elif flecha == b"K":
            return "IZQUIERDA"  # Flecha izquierda
        elif flecha == b"M":
            return "DERECHA"    # Flecha derecha
        return ""

    # Si no fue una flecha, se revisan las letras normales (minusculas o mayusculas)
    if tecla == b"a" or tecla == b"A":
        return "IZQUIERDA"
    elif tecla == b"d" or tecla == b"D":
        return "DERECHA"
    elif tecla == b"s" or tecla == b"S":
        return "ABAJO"
    elif tecla == b"w" or tecla == b"W":
        return "ROTAR"
    elif tecla == b" ":
        return "CAIDA_RAPIDA"
    elif tecla == b"q" or tecla == b"Q":
        return "SALIR"

    return ""