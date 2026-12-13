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
    # kbhit() revisa si hundimos alguna tecla, si no hundimos nada devuelve vacio y el juego sigue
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

    
def crear_tablero():
# Arma la matriz de 20 filas por 10 columnas llena de ceros (tablero vacío)
    tablero = []
    for f in range(FILAS):
        fila_nueva = []
        for c in range(COLUMNAS):
            fila_nueva.append(0)
        tablero.append(fila_nueva)
    return tablero


def generar_pieza():
    # Escoge un número al azar entre 0 y 6 para sacar una de las 7 fichas
    indice = random.randint(0, len(PIEZAS) - 1)
    plantilla = PIEZAS[indice]

    # Hacemos una copia celda por celda para no dañar el molde original cuando la giremos
    forma = []
    for f in range(len(plantilla)):
        fila_copia = []
        for c in range(len(plantilla[f])):
            fila_copia.append(plantilla[f][c])
        forma.append(fila_copia)

    # La ponemos centrada arriba del todo (fila 0)
    pos_x = (COLUMNAS // 2) - (len(forma[0]) // 2)
    pos_y = 0

    # Devolvemos la ficha empacada en una lista: [su_matriz, columna_x, fila_y]
    return [forma, pos_x, pos_y]


def rotar_matriz(forma):
    # Gira la matriz de la pieza 90 grados hacia la derecha usando dos ciclos anidados
    filas_orig = len(forma)
    cols_orig = len(forma[0])
    nueva_matriz = []

    # Lo que antes eran columnas ahora pasan a ser las nuevas filas
    for c in range(cols_orig):
        nueva_fila = []
        # Recorremos de abajo hacia arriba para que quede girada en sentido horario
        for f in range(filas_orig - 1, -1, -1):
            nueva_fila.append(forma[f][c])
        nueva_matriz.append(nueva_fila)

    return nueva_matriz

def es_posicion_valida(tablero, forma, pos_x, pos_y):
    # Revisa cada cuadrito de la pieza antes de moverla para ver si cabe ahí
    for f in range(len(forma)):
        for c in range(len(forma[f])):
            # Solo nos importan los cuadritos que tienen bloque (los que no son 0)
            if forma[f][c] != 0:
                tablero_x = pos_x + c
                tablero_y = pos_y + f

                # Si se sale por los lados o toca el piso, no se puede mover
                if tablero_x < 0 or tablero_x >= COLUMNAS or tablero_y >= FILAS:
                    return False

                # Si ya había otro bloque puesto en esa casilla, tampoco se puede mover
                if tablero_y >= 0 and tablero[tablero_y][tablero_x] != 0:
                    return False

    return True


def fijar_pieza(tablero, pieza):
    # Cuando la pieza ya no puede bajar más, la dejamos pegada permanentemente en el tablero
    forma = pieza[0]
    pos_x = pieza[1]
    pos_y = pieza[2]

    for f in range(len(forma)):
        for c in range(len(forma[f])):
            if forma[f][c] != 0:
                tablero_y = pos_y + f
                tablero_x = pos_x + c
                if 0 <= tablero_y < FILAS and 0 <= tablero_x < COLUMNAS:
                    tablero[tablero_y][tablero_x] = forma[f][c]

                    
def limpiar_filas_recursivo(tablero, fila, eliminadas):
    # Función recursiva: va subiendo desde la fila 19 hasta la 0 revisando si alguna se llenó

    # Caso base: si ya pasamos la fila 0 (llegamos a -1), terminamos y devolvemos cuántas borramos
    if fila < 0:
        return eliminadas

    # Revisamos si a esta fila le falta algún bloque (si tiene algún 0)
    fila_completa = True
    for c in range(COLUMNAS):
        if tablero[fila][c] == 0:
            fila_completa = False

    # Si no tenía ningún cero, la fila está llena
    if fila_completa:
        del tablero[fila]  # Borramos esa fila completa

        # Creamos una fila nueva llena de ceros y la metemos arriba del todo (posición 0)
        fila_vacia = []
        for c in range(COLUMNAS):
            fila_vacia.append(0)
        tablero.insert(0, fila_vacia)

        # Llamado recursivo: volvemos a revisar esta MISMA fila porque todo lo de arriba bajó un puesto
        return limpiar_filas_recursivo(tablero, fila, eliminadas + 1)

    # Llamado recursivo: si no estaba llena, pasamos a revisar la fila de más arriba
    return limpiar_filas_recursivo(tablero, fila - 1, eliminadas)


def dibujar_juego(tablero, pieza, puntaje, lineas, nivel):
    limpiar_pantalla()

    # Hacemos una copia rápida del tablero para pintar encima la ficha que va cayendo
    # sin que quede pegada todavía en el tablero real
    vista = []
    for f in range(FILAS):
        fila_copia = []
        for c in range(COLUMNAS):
            fila_copia.append(tablero[f][c])
        vista.append(fila_copia)

    # Metemos la ficha actual dentro de esa copia visual
    forma = pieza[0]
    pos_x = pieza[1]
    pos_y = pieza[2]
    for f in range(len(forma)):
        for c in range(len(forma[f])):
            if forma[f][c] != 0:
                vy = pos_y + f
                vx = pos_x + c
                if 0 <= vy < FILAS and 0 <= vx < COLUMNAS:
                    vista[vy][vx] = forma[f][c]

    # Techo del tablero
    print("+" + "--" * COLUMNAS + "+   TETRIS CLI")

    # Vamos imprimiendo fila por fila y al lado derecho ponemos el puntaje y los controles
    for f in range(FILAS):
        linea_tablero = ""
        for c in range(COLUMNAS):
            if vista[f][c] != 0:
                linea_tablero = linea_tablero + "[]"  # Así se ve un bloque
            else:
                linea_tablero = linea_tablero + " ."  # Así se ve un espacio vacío

        info = ""
        if f == 1:
            info = "   Puntaje : " + str(puntaje)
        elif f == 2:
            info = "   Lineas  : " + str(lineas)
        elif f == 3:
            info = "   Nivel   : " + str(nivel)
        elif f == 5:
            info = "   Controles:"
        elif f == 6:
            info = "   A / <- : Izquierda"
        elif f == 7:
            info = "   D / -> : Derecha"
        elif f == 8:
            info = "   S / v  : Bajar"
        elif f == 9:
            info = "   W / ^  : Rotar"
        elif f == 10:
            info = "   Espacio: Caida rapida"
        elif f == 11:
            info = "   Q      : Salir"

        print("|" + linea_tablero + "|" + info)

    # Piso del tablero
    print("+" + "--" * COLUMNAS + "+")
def ordenar_records(records):
    # Método burbuja clásico para ordenar los puntajes de mayor a menor
    n = len(records)
    for i in range(n):
        for j in range(0, n - i - 1):
            # Si el puntaje actual es menor que el de abajo, los intercambiamos
            if records[j][1] < records[j + 1][1]:
                temporal = records[j]
                records[j] = records[j + 1]
                records[j + 1] = temporal
    return records


def cargar_records():
    records = []

    # Si es la primera vez que juegan y el .txt no existe todavía, devolvemos la lista vacía
    if not os.path.exists(ARCHIVO_RECORDS):
        return records

    # Abrimos el archivo en modo lectura ("r") y sacamos cada nombre con su puntaje
    with open(ARCHIVO_RECORDS, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea_limpia = linea.strip()
            if "," in linea_limpia:
                partes = linea_limpia.split(",")
                nombre = partes[0]
                puntaje = int(partes[1])
                records.append([nombre, puntaje])

    return ordenar_records(records)

def guardar_record(nombre, puntaje):
    # Le quitamos comas al nombre para no dañar la separación del archivo, y si lo dejan vacío ponemos "Jugador"
    nombre_limpio = nombre.strip().replace(",", "")
    if nombre_limpio == "":
        nombre_limpio = "Jugador"

    # Traemos los récords viejos, metemos el nuevo y volvemos a ordenar todo
    records = cargar_records()
    records.append([nombre_limpio, puntaje])
    records = ordenar_records(records)

    # Solo dejamos guardar el Top 10 para que el archivo no crezca infinito
    limite = len(records)
    if limite > 10:
        limite = 10

    # Abrimos en modo escritura ("w") y guardamos cada récord como "nombre,puntaje"
    with open(ARCHIVO_RECORDS, "w", encoding="utf-8") as archivo:
        for i in range(limite):
            jugador = records[i][0]
            puntos = records[i][1]
            archivo.write(jugador + "," + str(puntos) + "\n")


def mostrar_records():
    limpiar_pantalla()
    records = cargar_records()

    print("==========================================")
    print("       TABLA DE RECORDS - TETRIS CLI      ")
    print("==========================================")

    if len(records) == 0:
        print("\n  Aun no hay puntuaciones registradas.\n")
    else:
        print("POS   JUGADOR                 PUNTAJE")
        print("------------------------------------------")
        for i in range(len(records)):
            posicion = str(i + 1)
            nombre = records[i][0]
            puntos = str(records[i][1])
            # ljust rellena con espacios para que las columnas queden derechitas
            print(posicion.ljust(5) + nombre.ljust(24) + puntos)

    print("==========================================")
    input("\nPresiona ENTER para volver al menu...")

def jugar_partida():
    tablero = crear_tablero()
    pieza = generar_pieza()

    puntaje = 0
    total_lineas = 0
    nivel = 1
    velocidad_caida = 0.55     # Empieza bajando cada 0.55 segundos
    ultimo_descenso = time.time()
    juego_activo = True
    hubo_cambio = True         # Sirve para repintar solo cuando pasa algo y evitar que titile la pantalla

    while juego_activo:
        if hubo_cambio:
            dibujar_juego(tablero, pieza, puntaje, total_lineas, nivel)
            hubo_cambio = False

        # Revisamos qué tecla hundió el jugador
        accion = leer_tecla()

        if accion == "SALIR":
            return

        elif accion == "IZQUIERDA":
            if es_posicion_valida(tablero, pieza[0], pieza[1] - 1, pieza[2]):
                pieza[1] = pieza[1] - 1
                hubo_cambio = True

        elif accion == "DERECHA":
            if es_posicion_valida(tablero, pieza[0], pieza[1] + 1, pieza[2]):
                pieza[1] = pieza[1] + 1
                hubo_cambio = True

        elif accion == "ABAJO":
            if es_posicion_valida(tablero, pieza[0], pieza[1], pieza[2] + 1):
                pieza[2] = pieza[2] + 1
                puntaje = puntaje + 1
                hubo_cambio = True

        elif accion == "ROTAR":
            forma_rotada = rotar_matriz(pieza[0])
            # Si al rotar pega contra una pared, intentamos correrla un espacio a la izquierda o derecha
            if es_posicion_valida(tablero, forma_rotada, pieza[1], pieza[2]):
                pieza[0] = forma_rotada
                hubo_cambio = True
            elif es_posicion_valida(tablero, forma_rotada, pieza[1] - 1, pieza[2]):
                pieza[0] = forma_rotada
                pieza[1] = pieza[1] - 1
                hubo_cambio = True
            elif es_posicion_valida(tablero, forma_rotada, pieza[1] + 1, pieza[2]):
                pieza[0] = forma_rotada
                pieza[1] = pieza[1] + 1
                hubo_cambio = True

        elif accion == "CAIDA_RAPIDA":
            # Baja la ficha de golpe hasta el fondo cuando hunden Espacio
            while es_posicion_valida(tablero, pieza[0], pieza[1], pieza[2] + 1):
                pieza[2] = pieza[2] + 1
                puntaje = puntaje + 2
            ultimo_descenso = 0
            hubo_cambio = True

        # Gravedad: revisa si ya pasó el tiempo para que la ficha baje sola una fila
        tiempo_actual = time.time()
        if tiempo_actual - ultimo_descenso >= velocidad_caida:
            if es_posicion_valida(tablero, pieza[0], pieza[1], pieza[2] + 1):
                pieza[2] = pieza[2] + 1
            else:
                # Si tocó fondo o cayó encima de otra ficha, la dejamos fija
                fijar_pieza(tablero, pieza)

                # Llamamos a la recursiva desde la última fila (19) para limpiar líneas completas
                lineas_borradas = limpiar_filas_recursivo(tablero, FILAS - 1, 0)

                if lineas_borradas > 0:
                    total_lineas = total_lineas + lineas_borradas
                    if lineas_borradas == 1:
                        puntaje = puntaje + (100 * nivel)
                    elif lineas_borradas == 2:
                        puntaje = puntaje + (300 * nivel)
                    elif lineas_borradas == 3:
                        puntaje = puntaje + (500 * nivel)
                    else:
                        puntaje = puntaje + (800 * nivel)

                    # Cada 5 líneas sube de nivel y la ficha cae más rápido (tope mínimo de 0.12s)
                    nivel = (total_lineas // 5) + 1
                    velocidad_caida = 0.55 - ((nivel - 1) * 0.05)
                    if velocidad_caida < 0.12:
                        velocidad_caida = 0.12

                # Sacamos la siguiente pieza arriba
                pieza = generar_pieza()

                # Si la ficha nueva nace chocando porque ya se llenó todo hasta arriba, perdiste
                if not es_posicion_valida(tablero, pieza[0], pieza[1], pieza[2]):
                    dibujar_juego(tablero, pieza, puntaje, total_lineas, nivel)
                    juego_activo = False

            ultimo_descenso = tiempo_actual
            hubo_cambio = True

        time.sleep(0.03)  # Pausa cortica para que la CPU no trabaje al 100%

    # Cuando pierde, mostramos el puntaje final y guardamos el nombre en el .txt
    print("\n==========================================")
    print("               GAME OVER                  ")
    print("   Puntaje final: " + str(puntaje) + " | Lineas: " + str(total_lineas))
    print("==========================================")
    nombre_jugador = input("Ingresa tu nombre para guardar el record: ")
    guardar_record(nombre_jugador, puntaje)
    print("Record guardado exitosamente!")
    time.sleep(1.5)

def menu_principal():
    # Bucle del menú inicial hasta que el jugador escoja salir
    while True:
        limpiar_pantalla()
        print("==========================================")
        print("                TETRIS CLI                ")
        print("==========================================")
        print("  1. Jugar partida")
        print("  2. Ver records")
        print("  3. Salir")
        print("==========================================")

        opcion = input("Selecciona una opcion (1-3): ").strip()

        if opcion == "1":
            jugar_partida()
        elif opcion == "2":
            mostrar_records()
        elif opcion == "3":
            limpiar_pantalla()
            print("Gracias por jugar Tetris CLI. Hasta pronto!")
            break
        else:
            print("Opcion no valida. Intenta de nuevo.")
            time.sleep(1)


# Arranca el programa
menu_principal()