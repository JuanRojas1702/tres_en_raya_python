# Tres en raya en Python

Proyecto final de Introducción a la Programación. Juego de consola que permite registrar usuarios, iniciar sesión y disputar una ronda de Tres en raya contra otra persona o contra la máquina.

## Requisitos

- Python 3 con soporte para `hashlib.pbkdf2_hmac`.
- IDLE, incluido habitualmente con la instalación de Python, o una terminal.
- No requiere instalar paquetes externos. Utiliza `hashlib`, `secrets`, `re`, `time` y `datetime`, de la biblioteca estándar.

## Cómo ejecutarlo en IDLE

1. Descarga el repositorio y, si viene en ZIP, extrae su contenido.
2. Abre IDLE.
3. Selecciona **File → Open** y abre `tres_en_raya.py`.
4. Presiona **F5** o selecciona **Run → Run Module**.
5. Interactúa con el menú en la ventana **Shell**.

También se puede ejecutar desde una terminal situada en la carpeta del proyecto:

```bash
python tres_en_raya.py
```

En sistemas donde el ejecutable se llama `python3`, utiliza `python3 tres_en_raya.py`.

## Primeros pasos

1. Elige **1. Registrar usuario** y crea una cuenta.
2. Para jugar contra otra persona, registra una segunda cuenta distinta.
3. Elige **2. Jugar una partida** y selecciona la modalidad.
4. Inicia sesión con los participantes requeridos.
5. Escribe la fila y la columna de cada jugada, usando números del **1 al 3**.
6. Al terminar la ronda, consulta los resultados desde el menú principal.

Los usuarios y las partidas se mantienen **solo durante la ejecución**. Al cerrar o reiniciar el programa, se pierden; hay que registrar nuevamente las cuentas.

## Modalidades y reglas

- **Jugador vs Jugador:** dos usuarios registrados y autenticados disputan una sola ronda en el mismo computador.
- **Jugador vs Máquina:** un usuario registrado juega como **X** contra el computador, que utiliza **O**.
- El tablero es de **3 × 3** y siempre comienza **X**.
- Gana quien complete tres símbolos propios en una fila, columna o diagonal.
- Si se llena el tablero sin una victoria, hay empate.
- Las coordenadas inválidas y las casillas ocupadas se rechazan sin consumir el turno.

### Estrategia de la máquina

La máquina elige su movimiento con estas prioridades:

1. Bloquear una victoria inmediata del jugador X.
2. Buscar una victoria inmediata para O.
3. Ocupar el centro, si está libre.
4. Ocupar la primera casilla vacía al recorrer el tablero por filas y columnas.

Para detectar amenazas, simula una jugada, comprueba si gana y restaura la casilla antes de decidir el movimiento definitivo. No analiza todas las jugadas futuras y puede perder ante amenazas dobles.

## Registro e inicio de sesión

- Rechaza nombres vacíos y nombres de usuario repetidos sin distinguir mayúsculas.
- El nombre `Maquina` está reservado para el computador.
- Valida el formato del correo con una expresión regular y comprobaciones adicionales.
- Rechaza correos repetidos y contraseñas vacías o formadas solo por espacios.
- Conserva cada cuenta como `[nombre, correo, sal, hash]`.
- Genera una sal aleatoria con `secrets.token_hex(16)`.
- Protege la contraseña con `hashlib.pbkdf2_hmac`, SHA-256 y 600.000 iteraciones.
- Durante el acceso, calcula un nuevo hash con la contraseña ingresada y la sal guardada; lo compara con el hash registrado.
- Permite un máximo de tres intentos fallidos por proceso de inicio de sesión. No aplica un bloqueo permanente.

La validación del correo comprueba su formato, no la existencia de la dirección. La contraseña se escribe mediante `input()`, por lo que queda visible en la consola; utiliza datos de prueba en las demostraciones.

## Puntajes, historial y estadísticas

| Resultado | Puntos |
|---|---:|
| Victoria | 3 |
| Empate | 1 para cada participante |
| Derrota | 0 |

Cada partida guarda participantes, modalidad, resultado, puntos, fecha y hora de inicio, y duración en segundos. La duración se muestra en minutos y segundos.

El programa ofrece:

- Clasificación separada por modalidad.
- Estadísticas individuales: partidas jugadas, victorias, empates, derrotas y puntos.
- Historial completo de un usuario o filtrado por fecha en formato **DD/MM/AAAA**.
- Clasificación ordenada por más puntos, después más victorias y, finalmente, nombre alfabético.

Las estadísticas se calculan a partir del historial para evitar duplicar puntajes. La máquina no tiene cuenta y no aparece en la clasificación de usuarios.

## Organización del código

Todo el programa está en `tres_en_raya.py`, dividido en nueve secciones comentadas:

| Sección | Responsabilidad |
|---|---|
| 1. Entradas | Solicitar opciones y coordenadas válidas. |
| 2. Usuarios e inicio de sesión | Validar registros y autenticar cuentas. |
| 3. Tablero y jugadas humanas | Crear, mostrar y modificar el tablero. |
| 4. Reglas | Comprobar victoria y tablero lleno. |
| 5. Jugadas de la máquina | Simular y elegir movimientos. |
| 6. Partida y puntajes | Alternar turnos y determinar resultados. |
| 7. Fecha, duración e historial | Registrar y consultar partidas. |
| 8. Estadísticas y clasificación | Acumular resultados y ordenar usuarios. |
| 9. Menú principal | Conectar los componentes del proyecto. |

La interacción comienza en la llamada final a `menu_principal()`.

## Conceptos de programación utilizados

- Listas para usuarios e historial.
- Un vector de dos posiciones para los puntos de X y O.
- Una matriz de 3 × 3 para el tablero.
- Funciones con parámetros y valores de retorno.
- Condicionales `if`, `elif` y `else`.
- Ciclos `for` y `while`, incluidos recorridos anidados.
- Validación mediante expresiones regulares y manejo de fechas inválidas con `try/except ValueError`.
- Fechas y horas con `datetime`; duración con `time.perf_counter()`.

## Archivos

```text
README.md          Descripción e instrucciones de uso.
tres_en_raya.py     Código completo del proyecto.
.gitignore         Archivos temporales que Git debe ignorar.
```

