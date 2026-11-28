
# TRES EN RAYA - PROYECTO FINAL DE INTRODUCCION A LA PROGRAMACION

import hashlib
import secrets
import re
import time
from datetime import datetime



# 1. ENTRADAS: pedir opciones validas sin convertir texto invalido

def pedir_opcion(mensaje, opciones):
    opcion = input(mensaje).strip()
    while opcion not in opciones:
        print("Opcion invalida. Opciones permitidas:", opciones)
        opcion = input(mensaje).strip()
    return opcion


def pedir_coordenada(mensaje):
    coordenada = pedir_opcion(mensaje, ["1", "2", "3"])
    # El usuario escribe 1, 2 o 3; la matriz utiliza 0, 1 o 2.
    return int(coordenada) - 1



# 2. USUARIOS E INICIO DE SESION 
# Cada usuario: [nombre, correo, sal, hash de la contrasena]
# Posiciones:       0       1      2             3
# La sal es un dato aleatorio que acompana a cada contrasena.


def proteger_contrasena(contrasena, sal):
    # hashlib produce un hash: no se guarda la contrasena original.
    # encode convierte texto a bytes; hex convierte el hash a texto.
    resultado = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"),
                                    sal.encode("utf-8"), 600000)
    return resultado.hex()


def buscar_usuario(usuarios, nombre):
    posicion = -1
    for i in range(len(usuarios)):
        if usuarios[i][0].lower() == nombre.lower():
            posicion = i
    return posicion


def validar_correo(correo):
    # Regex: nombre@dominio.extension. fullmatch revisa todo el texto.
    patron = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
    valido = re.fullmatch(patron, correo) != None
    if valido == True:
        partes = correo.split("@")
        if partes[0][0] == "." or partes[0][-1] == "." or ".." in correo:
            valido = False
        for dominio in partes[1].split("."):
            if dominio[0] == "-" or dominio[-1] == "-":
                valido = False
    return valido


def registrar_usuario(usuarios):
    print("\nREGISTRO DE USUARIO")
    nombre = input("Nombre de usuario: ").strip()
    if nombre == "":
        print("El nombre no puede estar vacio.")
    elif nombre.lower() == "maquina":
        print("El nombre Maquina esta reservado para el computador.")
    elif buscar_usuario(usuarios, nombre) != -1:
        print("Ese usuario ya esta registrado.")
    else:
        correo = input("Correo electronico: ").strip().lower()
        repetido = False
        for usuario in usuarios:
            if usuario[1] == correo:
                repetido = True
        if validar_correo(correo) == False:
            print("El correo no tiene un formato valido.")
        elif repetido == True:
            print("Ese correo ya esta registrado.")
        else:
            contrasena = input("Contrasena: ")
            if contrasena.strip() == "":
                print("La contrasena no puede estar vacia.")
            else:
                sal = secrets.token_hex(16)
                protegida = proteger_contrasena(contrasena, sal)
                usuarios.append([nombre, correo, sal, protegida])
                print("Usuario registrado correctamente.")


def iniciar_sesion(usuarios):
    intentos = 0
    posicion = -1
    while intentos < 3 and posicion == -1:
        nombre = input("Usuario: ").strip()
        contrasena = input("Contrasena: ")
        encontrado = buscar_usuario(usuarios, nombre)
        if encontrado != -1:
            protegida = proteger_contrasena(contrasena, usuarios[encontrado][2])

            if protegida == usuarios[encontrado][3]:
                posicion = encontrado
        if posicion == -1:
            intentos = intentos + 1
            print("Usuario o contrasena incorrectos.")
            print("Intentos restantes:", 3 - intentos)
    if posicion == -1:
        print("Se agotaron los tres intentos. Regresando al menu.")
    else:
        print("Bienvenido:", usuarios[posicion][0])
    return posicion


# 3. TABLERO Y JUGADAS HUMANAS 

def crear_tablero():
    return [[" ", " ", " "],
            [" ", " ", " "],
            [" ", " ", " "]]


def mostrar_tablero(tablero):
    print("\n    1   2   3")
    for fila in range(3):
        print(fila + 1, " ", tablero[fila][0], "|",
              tablero[fila][1], "|", tablero[fila][2])
        if fila < 2:
            print("   ---+---+---")
    print()


def colocar_simbolo(tablero, simbolo):
    valida = False
    while valida == False:
        fila = pedir_coordenada("Fila (1 a 3): ")
        columna = pedir_coordenada("Columna (1 a 3): ")
        if tablero[fila][columna] == " ":
            tablero[fila][columna] = simbolo
            valida = True
        else:
            print("La casilla esta ocupada. Elige otra.")



# 4. REGLAS: VICTORIA, EMPATE Y CAMBIO DE TURNO 

def verificar_ganador(tablero, simbolo):
    # Revisar las tres filas y las tres columnas.
    for i in range(3):
        if tablero[i][0] == simbolo and tablero[i][1] == simbolo and tablero[i][2] == simbolo:
            return True
        if tablero[0][i] == simbolo and tablero[1][i] == simbolo and tablero[2][i] == simbolo:
            return True
    # Revisar las dos diagonales.
    if tablero[0][0] == simbolo and tablero[1][1] == simbolo and tablero[2][2] == simbolo:
        return True
    if tablero[0][2] == simbolo and tablero[1][1] == simbolo and tablero[2][0] == simbolo:
        return True
    return False


def tablero_lleno(tablero):
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == " ":
                return False
    return True


# 5. JUGADAS DE LA MAQUINA 
# Humano: X. Maquina: O.
# Prioridad: bloquear, intentar ganar, centro y primera libre.


def buscar_jugada_inmediata(tablero, simbolo):
    # Probar cada casilla vacia y comprobar si completa tres simbolos.
    # Siempre se deshace la prueba antes de devolver la posicion.
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == " ":
                tablero[fila][columna] = simbolo
                gana = verificar_ganador(tablero, simbolo)
                tablero[fila][columna] = " "
                if gana == True:
                    return [fila, columna]
    return [-1, -1]


def elegir_jugada_maquina(tablero):
    # Si X ganaria en el siguiente turno, colocar O en esa casilla.
    posicion = buscar_jugada_inmediata(tablero, "X")
    if posicion[0] != -1:
        return posicion
    # Si no hay amenaza, buscar una victoria inmediata para O.
    posicion = buscar_jugada_inmediata(tablero, "O")
    if posicion[0] != -1:
        return posicion
    if tablero[1][1] == " ":
        return [1, 1]
    for fila in range(3):
        for columna in range(3):
            if tablero[fila][columna] == " ":
                return [fila, columna]
    return [-1, -1]


def jugar_maquina(tablero):
    posicion = elegir_jugada_maquina(tablero)
    if posicion[0] != -1:
        tablero[posicion[0]][posicion[1]] = "O"
        print("Maquina juega en fila", posicion[0] + 1,
              "y columna", posicion[1] + 1)


# 6. PARTIDA COMPLETA Y PUNTAJES 
# Una sola ronda en ambas modalidades. Siempre comienza X.
# Resultado devuelto: "X", "O" o "Empate".

def jugar_partida(nombre_x, nombre_o, modalidad):
    tablero = crear_tablero()
    turno = "X"
    resultado = ""
    print("\nNUEVA PARTIDA -", modalidad)
    print("X:", nombre_x, "| O:", nombre_o)
    mostrar_tablero(tablero)
    while resultado == "":
        if turno == "X":
            print("Turno de", nombre_x, "(X)")
            colocar_simbolo(tablero, "X")
        else:
            print("Turno de", nombre_o, "(O)")
            if modalidad == "Jugador vs Maquina":
                jugar_maquina(tablero)
            else:
                colocar_simbolo(tablero, "O")
        mostrar_tablero(tablero)
        # Comprobar victoria antes que empate: la ultima jugada puede ganar.
        if verificar_ganador(tablero, turno) == True:
            resultado = turno
        elif tablero_lleno(tablero) == True:
            resultado = "Empate"
        elif turno == "X":
            turno = "O"
        else:
            turno = "X"
    if resultado == "X":
        print("Gano", nombre_x)
    elif resultado == "O":
        print("Gano", nombre_o)
    else:
        print("La partida termino en empate.")
    return resultado


def obtener_puntos(resultado):
    # Vector: puntos del participante X y del participante O.
    puntos = [0, 0]
    if resultado == "X":
        puntos[0] = 3
    elif resultado == "O":
        puntos[1] = 3
    else:
        puntos = [1, 1]
    return puntos


# 7. FECHA, DURACION E HISTORIAL 
# Cada partida se guarda como una lista con estos campos:
# [nombre_x, nombre_o, modalidad, resultado, puntos_x, puntos_o,
#  fecha de inicio, hora de inicio, duracion en segundos]
# Indices: 0, 1, 2, 3, 4, 5, 6, 7, 8 respectivamente.


def registrar_partida(historial, nombre_x, nombre_o, modalidad):
    fecha_inicio = datetime.now()
    inicio = time.perf_counter()
    resultado = jugar_partida(nombre_x, nombre_o, modalidad)
    duracion = time.perf_counter() - inicio
    puntos = obtener_puntos(resultado)
    fecha = fecha_inicio.strftime("%d/%m/%Y")
    hora = fecha_inicio.strftime("%H:%M:%S")
    historial.append([nombre_x, nombre_o, modalidad, resultado,
                      puntos[0], puntos[1], fecha, hora, duracion])
    print("Puntos de", nombre_x + ":", puntos[0])
    print("Puntos de", nombre_o + ":", puntos[1])
    print("Duracion:", formatear_duracion(duracion))
    print("Partida guardada en el historial.")


def formatear_duracion(segundos):
    total = int(segundos)
    minutos = total // 60
    restantes = total % 60
    return str(minutos) + " min " + str(restantes) + " s"


def pedir_fecha():
    fecha = input("Fecha (DD/MM/AAAA): ").strip()
    valida = False
    while valida == False:
        # La regex revisa el formato; datetime comprueba si la fecha existe.
        if re.fullmatch(r"\d{2}/\d{2}/\d{4}", fecha) == None:
            print("Escribe la fecha con el formato DD/MM/AAAA.")
        else:
            try:
                datetime.strptime(fecha, "%d/%m/%Y")
                valida = True
            except ValueError:
                print("Esa fecha no existe en el calendario.")
        if valida == False:
            fecha = input("Fecha (DD/MM/AAAA): ").strip()
    return fecha


def mostrar_historial(usuarios, historial):
    nombre = input("Usuario que deseas consultar: ").strip()
    posicion = buscar_usuario(usuarios, nombre)
    if posicion == -1:
        print("Ese usuario no esta registrado.")
        return
    nombre = usuarios[posicion][0]
    print("1. Historial completo")
    print("2. Filtrar por fecha")
    opcion = pedir_opcion("Elige una opcion: ", ["1", "2"])
    fecha = ""
    if opcion == "2":
        fecha = pedir_fecha()
    cantidad = 0
    print("\nHISTORIAL DE", nombre)
    for partida in historial:
        if nombre == partida[0] or nombre == partida[1]:
            if fecha == "" or fecha == partida[6]:
                cantidad = cantidad + 1
                if nombre == partida[0]:
                    rival = partida[1]
                    simbolo = "X"
                    puntos = partida[4]
                else:
                    rival = partida[0]
                    simbolo = "O"
                    puntos = partida[5]
                if partida[3] == "Empate":
                    resultado = "Empate"
                elif partida[3] == simbolo:
                    resultado = "Victoria"
                else:
                    resultado = "Derrota"
                print("\nPartida", cantidad, "|", partida[2])
                print("Rival:", rival, "| Resultado:", resultado)
                print("Fecha:", partida[6], "| Hora:", partida[7])
                print("Puntos:", puntos, "| Duracion:", formatear_duracion(partida[8]))
    if cantidad == 0:
        print("No hay partidas que coincidan con la consulta.")



# 8. ESTADISTICAS Y CLASIFICACION POR MODALIDAD 
# Se calculan desde el historial para no duplicar los puntajes.
# Fila estadistica: [nombre, jugadas, victorias, empates, derrotas, puntos]

def calcular_estadisticas(usuarios, historial, modalidad):
    estadisticas = []
    for usuario in usuarios:
        datos = [usuario[0], 0, 0, 0, 0, 0]
        for partida in historial:
            if partida[2] == modalidad:
                simbolo = ""
                puntos = 0
                if partida[0] == usuario[0]:
                    simbolo = "X"
                    puntos = partida[4]
                elif partida[1] == usuario[0]:
                    simbolo = "O"
                    puntos = partida[5]
                if simbolo != "":
                    datos[1] = datos[1] + 1
                    datos[5] = datos[5] + puntos
                    if partida[3] == "Empate":
                        datos[3] = datos[3] + 1
                    elif partida[3] == simbolo:
                        datos[2] = datos[2] + 1
                    else:
                        datos[4] = datos[4] + 1
        if datos[1] > 0:
            estadisticas.append(datos)
    # La maquina no tiene cuenta y no aparece en esta lista.
    return estadisticas


def ordenar_clasificacion(estadisticas):
    # Ordenar con ciclos: puntos, victorias y nombre alfabetico.
    for i in range(len(estadisticas)):
        for j in range(i + 1, len(estadisticas)):
            cambiar = False
            if estadisticas[j][5] > estadisticas[i][5]:
                cambiar = True
            elif estadisticas[j][5] == estadisticas[i][5]:
                if estadisticas[j][2] > estadisticas[i][2]:
                    cambiar = True
                elif estadisticas[j][2] == estadisticas[i][2]:
                    if estadisticas[j][0].lower() < estadisticas[i][0].lower():
                        cambiar = True
            if cambiar == True:
                auxiliar = estadisticas[i]
                estadisticas[i] = estadisticas[j]
                estadisticas[j] = auxiliar


def elegir_modalidad():
    print("\nMODALIDADES - UNA SOLA RONDA")
    print("1. Jugador vs Jugador")
    print("2. Jugador vs Maquina")
    opcion = pedir_opcion("Elige una modalidad: ", ["1", "2"])
    if opcion == "1":
        return "Jugador vs Jugador"
    return "Jugador vs Maquina"


def mostrar_clasificacion(usuarios, historial):
    modalidad = elegir_modalidad()
    estadisticas = calcular_estadisticas(usuarios, historial, modalidad)
    ordenar_clasificacion(estadisticas)
    print("\nCLASIFICACION -", modalidad)
    if len(estadisticas) == 0:
        print("No hay partidas registradas en esta modalidad.")
    else:
        print("Puesto | Usuario | Jugadas | Victorias | Empates | Derrotas | Puntos")
        for i in range(len(estadisticas)):
            datos = estadisticas[i]
            print(i + 1, "|", datos[0], "|", datos[1], "|", datos[2],
                  "|", datos[3], "|", datos[4], "|", datos[5])


def mostrar_estadisticas(usuarios, historial):
    nombre = input("Usuario que deseas consultar: ").strip()
    posicion = buscar_usuario(usuarios, nombre)
    if posicion == -1:
        print("Ese usuario no esta registrado.")
        return
    modalidad = elegir_modalidad()
    estadisticas = calcular_estadisticas(usuarios, historial, modalidad)
    encontrado = False
    for datos in estadisticas:
        if datos[0] == usuarios[posicion][0]:
            encontrado = True
            print("\nESTADISTICAS DE", datos[0], "-", modalidad)
            print("Partidas jugadas:", datos[1])
            print("Victorias:", datos[2], "| Empates:", datos[3], "| Derrotas:", datos[4])
            print("Puntos acumulados:", datos[5])
    if encontrado == False:
        print("El usuario no tiene partidas en esta modalidad.")


# 9. CONEXION DE LOS COMPONENTES Y MENU PRINCIPAL 


def iniciar_juego(usuarios, historial):
    modalidad = elegir_modalidad()
    minimo = 1
    if modalidad == "Jugador vs Jugador":
        minimo = 2
    if len(usuarios) < minimo:
        print("Debes registrar al menos", minimo, "usuario(s) para esta modalidad.")
        return
    print("\nINICIO DE SESION - JUGADOR X")
    jugador_x = iniciar_sesion(usuarios)
    if jugador_x == -1:
        return
    nombre_x = usuarios[jugador_x][0]
    nombre_o = "Maquina"
    if modalidad == "Jugador vs Jugador":
        print("\nINICIO DE SESION - JUGADOR O")
        jugador_o = iniciar_sesion(usuarios)
        if jugador_o == -1:
            return
        if jugador_x == jugador_o:
            print("Los jugadores deben ser usuarios diferentes. Regresando al menu.")
            return
        nombre_o = usuarios[jugador_o][0]
    registrar_partida(historial, nombre_x, nombre_o, modalidad)


def menu_principal():
    usuarios = []
    historial = []
    opcion = ""
    print("TRES EN RAYA - PROYECTO FINAL")
    print("Los datos se conservan durante esta ejecucion del programa.")
    while opcion != "6":
        print("\nMENU PRINCIPAL")
        print("1. Registrar usuario")
        print("2. Jugar una partida")
        print("3. Consultar clasificacion")
        print("4. Consultar estadisticas de un usuario")
        print("5. Consultar historial")
        print("6. Salir")
        opcion = pedir_opcion("Elige una opcion: ", ["1", "2", "3", "4", "5", "6"])
        if opcion == "1":
            registrar_usuario(usuarios)
        elif opcion == "2":
            iniciar_juego(usuarios, historial)
        elif opcion == "3":
            mostrar_clasificacion(usuarios, historial)
        elif opcion == "4":
            mostrar_estadisticas(usuarios, historial)
        elif opcion == "5":
            mostrar_historial(usuarios, historial)
        else:
            print("Hasta pronto.")

menu_principal()
