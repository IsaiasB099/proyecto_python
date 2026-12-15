# 30 proyectos de Python: de principiante a avanzado

Especificaciones pensadas para dos usos:

1. **Que opencode (u otro agente) genere una versión de referencia** de cada proyecto.
2. **Que vos programes tu propia versión a mano** mirando esa referencia solo cuando te trabes.

---

## 0. Cómo usar este documento

### Flujo recomendado por proyecto

1. Leé la especificación del proyecto (objetivos, requisitos, criterios).
2. Intentá programarlo vos primero, aunque sea una versión mínima.
3. Si te trabás más de 30-45 minutos, pedile a opencode **solo una pista**, no la solución.
4. Al terminar, pedile que genere su versión en `referencia/` y **compará** con la tuya (estructura, nombres, manejo de errores).
5. Corré las pruebas de los criterios de aceptación contra tu versión.

### Estructura de carpetas sugerida

```
python-30/
├── 01-calculadora/
│   ├── referencia/      # versión generada por el agente
│   └── mi_version/      # tu versión, escrita a mano
├── 02-adivina-numero/
│   ├── referencia/
│   └── mi_version/
...
```

Las estructuras de archivos que figuran en cada proyecto describen el contenido de **una** de esas dos carpetas.

### Prompt base para opencode (copiar y pegar)

```text
Actuá como mentor de Python. Implementá el proyecto [NN - nombre] siguiendo
exactamente esta especificación: [pegar la sección del proyecto].
Reglas:
- Python 3.11+, solo las dependencias listadas en la especificación.
- Respetá la estructura de archivos indicada.
- Código PEP 8, con type hints y docstrings cortos.
- Incluí las pruebas de los criterios de aceptación (pytest cuando se indique).
- Poné comentarios en español que expliquen el POR QUÉ de las decisiones clave.
- Al final, listá 3 conceptos que debería estudiar para entender el código.
```

### Prompt para pedir pistas (sin spoilers)

```text
Estoy escribiendo a mano el proyecto [NN]. Esto es lo que tengo: [código/error].
No me des la solución completa. Dame solo la pista 1 de 3, en forma de pregunta
o de un fragmento de máximo 3 líneas.
```

### Convenciones globales (aplican a todos los proyectos)

| Tema | Convención |
|---|---|
| Versión | Python 3.11 o superior |
| Entorno | Un entorno virtual por proyecto: `python -m venv .venv` |
| Dependencias | `requirements.txt` si hay externas (o `pyproject.toml` desde el proyecto 27) |
| Estilo | PEP 8; formateo con `ruff format` o `black` |
| Git | Un repositorio, commits pequeños con mensajes claros |
| Pruebas | `pytest` desde el proyecto 10; antes, verificación manual con los criterios |
| Documentación | `README.md` corto en cada proyecto: qué hace, cómo instalarlo, cómo correrlo |
| Ejecución | Los programas de consola se ejecutan con `python main.py` salvo que se indique otra cosa |

### Archivos comunes que se omiten en los árboles

Para no repetir, **todos** los proyectos incluyen: `README.md`, `.gitignore` (con `.venv/`, `__pycache__/`) y, si hay dependencias, `requirements.txt`.

---

## Índice

| # | Proyecto | Nivel | Tiempo |
|---|---|---|---|
| 1 | Calculadora de consola | Principiante | 2-4 h |
| 2 | Adivina el número | Principiante | 2-4 h |
| 3 | Conversor de unidades | Principiante | 3-5 h |
| 4 | Piedra, papel o tijera | Principiante | 3-5 h |
| 5 | Lista de tareas (To-Do) en consola | Principiante | 4-6 h |
| 6 | Generador de contraseñas seguras | Principiante | 2-4 h |
| 7 | Ahorcado | Principiante | 4-6 h |
| 8 | Libreta de contactos con JSON | Principiante | 5-8 h |
| 9 | Analizador de texto | Principiante | 4-6 h |
| 10 | Quiz con puntuación y pruebas | Principiante | 6-9 h |
| 11 | Gestor de gastos personales | Intermedio | 8-12 h |
| 12 | Organizador automático de archivos | Intermedio | 6-10 h |
| 13 | Analizador de logs con regex | Intermedio | 6-9 h |
| 14 | CLI de notas con SQLite | Intermedio | 8-12 h |
| 15 | Tres en raya con IA (minimax) | Intermedio | 8-12 h |
| 16 | Análisis de datos con pandas | Intermedio | 8-12 h |
| 17 | Web scraper de catálogo | Intermedio | 8-12 h |
| 18 | Pomodoro con GUI (Tkinter) | Intermedio | 8-12 h |
| 19 | Buscador de rutas en laberinto | Intermedio | 10-15 h |
| 20 | Generador de informes Excel | Intermedio | 8-12 h |
| 21 | API REST con FastAPI | Avanzado | 12-18 h |
| 22 | Panel del clima (API pública) | Avanzado | 10-15 h |
| 23 | Acortador de URLs con Flask | Avanzado | 15-20 h |
| 24 | Estructuras de datos desde cero | Avanzado | 12-18 h |
| 25 | Motor de búsqueda TF-IDF | Avanzado | 15-20 h |
| 26 | Intérprete de mini-lenguaje | Avanzado | 18-25 h |
| 27 | CLI publicable como paquete | Avanzado | 12-18 h |
| 28 | Predicción con machine learning | Avanzado | 15-20 h |
| 29 | Pipeline ETL concurrente | Avanzado | 15-22 h |
| 30 | Proyecto final integrador | Avanzado | 30-50 h |

---

# 🟢 NIVEL PRINCIPIANTE

---

## Proyecto 1: Calculadora de consola
**Nivel:** Principiante · **Tiempo:** 2-4 h

### Objetivos
Perder el miedo al código; dominar entrada/salida y decisiones básicas.

### Requisitos funcionales
- RF1. Pide dos números y una operación (`+`, `-`, `*`, `/`).
- RF2. Muestra el resultado con formato claro.
- RF3. Maneja la división entre cero con un mensaje amable.
- RF4. Si el usuario escribe algo no numérico, vuelve a pedir el dato.
- RF5. Permite repetir cálculos hasta escribir `salir`.

### Conceptos de Python
Variables, tipos (`int`, `float`, `str`), `input`/`print`, f-strings, `if/elif/else`, funciones, `try/except ValueError`.

### Dependencias
Ninguna (biblioteca estándar).

### Estructura de archivos
```
calculadora/
├── main.py        # bucle principal e interacción
└── operaciones.py # funciones sumar, restar, multiplicar, dividir
```

### Criterios de aceptación y pruebas
- `2 + 3` → `5`.
- `10 / 0` → mensaje de error sin que el programa se cierre.
- Escribir `abc` como número → pide el dato otra vez.
- `salir` termina el programa limpiamente.
- Las funciones de `operaciones.py` no usan `input` ni `print`.

### Extensiones
Potencia y módulo; historial de operaciones de la sesión; usar el resultado anterior (`ans`).

---

## Proyecto 2: Adivina el número
**Nivel:** Principiante · **Tiempo:** 2-4 h

### Objetivos
Dominar bucles `while` y la lógica de un juego simple.

### Requisitos funcionales
- RF1. La computadora elige un entero secreto entre 1 y 100.
- RF2. El jugador intenta adivinar; el programa responde "mayor" o "menor".
- RF3. Límite de 7 intentos; al agotarse, revela el número.
- RF4. Entradas inválidas no consumen intento.
- RF5. Al ganar, muestra cuántos intentos usó.

### Conceptos de Python
`while`, `break`, comparaciones, contadores, validación de entrada, módulo `random`.

### Dependencias
Ninguna (usa `random` de la estándar).

### Estructura de archivos
```
adivina_numero/
└── main.py
```

### Criterios de aceptación y pruebas
- El número secreto siempre está en `[1, 100]` (verificar en 1000 ejecuciones).
- Escribir `abc` o `150` no cuenta como intento.
- Tras 7 fallos el juego termina y muestra el número.

### Extensiones
Niveles de dificultad (rango e intentos); modo inverso, donde la computadora adivina tu número con búsqueda binaria; guardar la mejor puntuación en un archivo.

---

## Proyecto 3: Conversor de unidades
**Nivel:** Principiante · **Tiempo:** 3-5 h

### Objetivos
Organizar el código en funciones reutilizables y usar diccionarios como tablas.

### Requisitos funcionales
- RF1. Menú con al menos 3 categorías: temperatura, longitud, peso.
- RF2. El usuario elige categoría, unidad de origen, unidad de destino y valor.
- RF3. Muestra el resultado con 2 decimales.
- RF4. Unidades inexistentes dan un error controlado.
- RF5. Sin `if` repetidos por cada unidad: usar un diccionario de factores.

### Conceptos de Python
Funciones con retorno, diccionarios, menús con bucle, formato `:.2f`.

### Dependencias
Ninguna.

### Estructura de archivos
```
conversor/
├── main.py        # menú
└── conversiones.py # funciones y tablas de factores
```

### Criterios de aceptación y pruebas
- 0 °C → 32 °F; 100 °C → 212 °F.
- 1 km → 1000 m; 1 kg → 2.2046 lb (aprox.).
- Unidad inválida → mensaje, sin excepción.

### Extensiones
Moneda con tasas fijas en un diccionario; menú generado automáticamente desde las tablas; conversión inversa automática.

---

## Proyecto 4: Piedra, papel o tijera
**Nivel:** Principiante · **Tiempo:** 3-5 h

### Objetivos
Modelar reglas con estructuras de datos en lugar de muchos `if`.

### Requisitos funcionales
- RF1. El jugador elige piedra, papel o tijera; la computadora elige al azar.
- RF2. Se juega al mejor de N rondas (N configurable).
- RF3. Marcador visible tras cada ronda y ganador final.
- RF4. Opción de revancha al terminar.
- RF5. Las reglas se definen en un diccionario (qué vence a qué).

### Conceptos de Python
Listas, tuplas, diccionarios, `random.choice`, funciones que se llaman entre sí.

### Dependencias
Ninguna.

### Estructura de archivos
```
ppt/
├── main.py
└── reglas.py   # diccionario de reglas y función decidir_ganador
```

### Criterios de aceptación y pruebas
- Las 9 combinaciones de jugada dan el resultado correcto.
- "PIEDRA" y "piedra" se aceptan igual.
- El ganador se determina al llegar a la mayoría de rondas.

### Extensiones
Variante piedra-papel-tijera-lagarto-Spock; estadísticas acumuladas en archivo; IA que intenta detectar tus patrones.

---

## Proyecto 5: Lista de tareas (To-Do) en consola
**Nivel:** Principiante · **Tiempo:** 4-6 h

### Objetivos
Practicar CRUD completo sobre datos en memoria.

### Requisitos funcionales
- RF1. Agregar tarea con título.
- RF2. Listar tareas numeradas, indicando si están completadas.
- RF3. Marcar una tarea como completada.
- RF4. Eliminar una tarea.
- RF5. Filtrar por pendientes o completadas.

### Conceptos de Python
Listas de diccionarios, `enumerate`, `pop`, slicing, `sorted(key=...)`, comprensiones de lista.

### Dependencias
Ninguna.

### Estructura de archivos
```
todo/
├── main.py
└── tareas.py   # funciones agregar, listar, completar, eliminar
```

### Criterios de aceptación y pruebas
- Eliminar un índice inexistente muestra un error sin romper el programa.
- Una tarea completada no aparece en el filtro de pendientes.
- Los números mostrados coinciden con los índices usados para operar.

### Extensiones
Prioridades y ordenamiento; fechas límite; deshacer la última acción con una pila.

---

## Proyecto 6: Generador de contraseñas seguras
**Nivel:** Principiante · **Tiempo:** 2-4 h

### Objetivos
Usar módulos estándar y entender la diferencia entre aleatoriedad común y segura.

### Requisitos funcionales
- RF1. Longitud configurable entre 8 y 64.
- RF2. Opciones: mayúsculas, minúsculas, números, símbolos.
- RF3. Garantiza al menos un carácter de cada tipo activado.
- RF4. Valida las entradas del usuario.
- RF5. Genera varias contraseñas a pedido.

### Conceptos de Python
`import`, argumentos con valores por defecto, `str.join`, cadenas, validación.

### Dependencias
Ninguna (usa `secrets` y `string` de la estándar).

### Estructura de archivos
```
passgen/
├── main.py
└── generador.py
```

### Criterios de aceptación y pruebas
- Con las 4 opciones activas, 1000 contraseñas contienen los 4 tipos.
- La longitud siempre es la pedida.
- Longitud 5 o 100 es rechazada con mensaje claro.

### Extensiones
Medidor de fortaleza; frases tipo "diceware"; excluir caracteres ambiguos (`l`, `1`, `O`, `0`).

---

## Proyecto 7: Ahorcado
**Nivel:** Principiante · **Tiempo:** 4-6 h

### Objetivos
Manipular cadenas y conjuntos; leer un archivo de palabras.

### Requisitos funcionales
- RF1. Elige una palabra al azar desde `palabras.txt`.
- RF2. Muestra la palabra con guiones y las letras adivinadas.
- RF3. Máximo 6 errores, con dibujo ASCII del ahorcado.
- RF4. Muestra las letras ya usadas; repetir una no penaliza.
- RF5. Mensajes de victoria y derrota.

### Conceptos de Python
Cadenas (indexado, `lower`, `in`), `set`, `with open(...)`, bucles.

### Dependencias
Ninguna.

### Estructura de archivos
```
ahorcado/
├── main.py
├── palabras.txt
└── dibujo.py    # lista de etapas ASCII
```

### Criterios de aceptación y pruebas
- Letra repetida no suma error.
- Ganar y perder terminan la partida correctamente.
- Si falta `palabras.txt`, muestra un error claro.

### Extensiones
Categorías de palabras; manejo de acentos; pedir una pista a cambio de un intento.

---

## Proyecto 8: Libreta de contactos con JSON
**Nivel:** Principiante · **Tiempo:** 5-8 h

### Objetivos
Persistir datos entre ejecuciones y manejar errores de archivos.

### Requisitos funcionales
- RF1. Agregar, buscar, editar y eliminar contactos (nombre, teléfono, correo).
- RF2. Los datos se guardan en `contactos.json` automáticamente.
- RF3. Si el archivo no existe, se crea vacío; si está corrupto, avisa y no lo pisa.
- RF4. Búsqueda por nombre (parcial, sin distinguir mayúsculas).
- RF5. No permite dos contactos con el mismo nombre.

### Conceptos de Python
Diccionarios anidados, `json`, `pathlib`, excepciones (`FileNotFoundError`, `JSONDecodeError`), `if __name__ == "__main__"`.

### Dependencias
Ninguna.

### Estructura de archivos
```
contactos/
├── main.py
├── almacenamiento.py   # cargar / guardar JSON
└── contactos.json      # se genera solo
```

### Criterios de aceptación y pruebas
- Primera ejecución sin archivo funciona.
- Un JSON con basura produce un mensaje claro, sin perder los datos originales.
- Reiniciar el programa conserva los contactos.

### Extensiones
Validar teléfono y correo; exportar a CSV; copia de seguridad automática antes de guardar.

---

## Proyecto 9: Analizador de texto
**Nivel:** Principiante · **Tiempo:** 4-6 h

### Objetivos
Procesar texto real y contar frecuencias.

### Requisitos funcionales
- RF1. Recibe la ruta de un `.txt` (por ejemplo, un libro de Project Gutenberg).
- RF2. Reporta total de palabras, de líneas y de palabras únicas.
- RF3. Muestra las 10 palabras más frecuentes, ignorando stopwords.
- RF4. Calcula la longitud media de palabra.
- RF5. Ignora mayúsculas y puntuación al contar.

### Conceptos de Python
Métodos de `str`, `split`, `strip`, diccionarios de conteo, `sorted` con `key`/`lambda`, lectura línea a línea.

### Dependencias
Ninguna (usa `collections.Counter` de la estándar tras hacerlo a mano una vez).

### Estructura de archivos
```
analizador_texto/
├── main.py
├── analisis.py
├── stopwords_es.txt
└── ejemplo.txt
```

### Criterios de aceptación y pruebas
- Archivo vacío: reporta ceros sin romperse.
- "Hola, hola." cuenta `hola` dos veces.
- El top 10 está ordenado de mayor a menor.

### Extensiones
Histograma en ASCII; comparar dos textos; análisis por capítulo.

---

## Proyecto 10: Quiz con puntuación y pruebas
**Nivel:** Principiante · **Tiempo:** 6-9 h

### Objetivos
Unir todo en un programa modular y empezar con pruebas unitarias.

### Requisitos funcionales
- RF1. Carga preguntas desde `preguntas.json` (opción múltiple y verdadero/falso).
- RF2. Hace N preguntas elegidas al azar sin repetir.
- RF3. Calcula la puntuación y muestra el resumen con aciertos y errores.
- RF4. Guarda un ranking con los 5 mejores puntajes.
- RF5. La lógica no usa `input` ni `print` (se puede probar sola).

### Conceptos de Python
Módulos propios, separación lógica/interfaz, funciones puras, `random.sample`, `pytest`, `assert`.

### Dependencias
`pytest`.

### Estructura de archivos
```
quiz/
├── main.py
├── quiz/
│   ├── __init__.py
│   ├── preguntas.py    # carga y selección
│   ├── puntuacion.py   # cálculo y ranking
│   └── interfaz.py     # input/print
├── data/
│   └── preguntas.json
└── tests/
    ├── test_preguntas.py
    └── test_puntuacion.py
```

### Criterios de aceptación y pruebas
- `pytest` pasa con al menos 5 pruebas.
- Casos límite: 0 aciertos, todos acertados, menos preguntas disponibles que las pedidas.
- Las preguntas de una partida no se repiten.

### Extensiones
Temporizador por pregunta; editor de preguntas desde el programa; categorías.

---

# 🟡 NIVEL INTERMEDIO

---

## Proyecto 11: Gestor de gastos personales
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Introducir la POO con una aplicación realista de datos en CSV.

### Requisitos funcionales
- RF1. Registrar gastos e ingresos (monto, categoría, fecha, descripción).
- RF2. Guardar y cargar desde `movimientos.csv`.
- RF3. Resumen mensual por categoría y balance.
- RF4. Filtrar por rango de fechas y categoría.
- RF5. Validar fechas y montos (positivos).

### Conceptos de Python
Clases, `__init__`, `__str__`, `@dataclass`, `csv`, `datetime`, agrupación con diccionarios.

### Dependencias
Ninguna.

### Estructura de archivos
```
gastos/
├── main.py
├── gastos/
│   ├── __init__.py
│   ├── modelos.py       # Movimiento (dataclass)
│   ├── gestor.py        # clase Gestor
│   └── almacenamiento.py
├── data/movimientos.csv
└── tests/test_gestor.py
```

### Criterios de aceptación y pruebas
- Un mes sin movimientos devuelve balance 0.
- Fecha inválida o monto negativo se rechazan.
- Reabrir el programa conserva los datos.
- Pruebas de resumen con datos conocidos.

### Extensiones
Presupuesto por categoría con alertas; herencia `Ingreso`/`Gasto`; gráfico de barras en texto.

---

## Proyecto 12: Organizador automático de archivos
**Nivel:** Intermedio · **Tiempo:** 6-10 h

### Objetivos
Automatizar tareas del sistema de archivos con seguridad.

### Requisitos funcionales
- RF1. Recibe una carpeta y la ordena en subcarpetas por tipo (Imágenes, Documentos, Videos, Otros).
- RF2. Modo `--dry-run` que solo muestra qué haría.
- RF3. Nombres repetidos no se sobrescriben (añade sufijo `_1`, `_2`).
- RF4. Registra cada movimiento en un log.
- RF5. Las reglas extensión → carpeta están en un archivo de configuración.

### Conceptos de Python
`pathlib`, `shutil`, `logging`, `argparse`, diccionario de reglas.

### Dependencias
Ninguna.

### Estructura de archivos
```
organizador/
├── organizador/
│   ├── __init__.py
│   ├── cli.py
│   ├── reglas.py
│   └── mover.py
├── reglas.json
└── tests/test_mover.py
```

### Criterios de aceptación y pruebas
- Con `--dry-run` no se mueve ningún archivo.
- Dos archivos con el mismo nombre terminan ambos en destino.
- Pruebas con carpetas temporales (`tmp_path` de pytest).

### Extensiones
Organizar por fecha; deshacer el último movimiento leyendo el log; detectar duplicados con `hashlib`.

---

## Proyecto 13: Analizador de logs con regex
**Nivel:** Intermedio · **Tiempo:** 6-9 h

### Objetivos
Extraer información estructurada de texto desordenado.

### Requisitos funcionales
- RF1. Lee un log estilo servidor web línea a línea, sin cargar todo en memoria.
- RF2. Extrae IP, fecha, método, ruta y código de estado con una regex.
- RF3. Reporta top N de IPs, errores por hora y conteo de códigos de estado.
- RF4. Cuenta y omite líneas mal formadas.
- RF5. Se usa como `python logs.py archivo.log --top 5`.

### Conceptos de Python
`re` (grupos, `compile`), generadores, `collections.defaultdict`, `argparse`, `heapq.nlargest`.

### Dependencias
Ninguna.

### Estructura de archivos
```
logs/
├── logs.py            # punto de entrada con argparse
├── parser.py          # regex y generador de registros
├── estadisticas.py
├── ejemplo.log
└── tests/test_parser.py
```

### Criterios de aceptación y pruebas
- Líneas válidas e inválidas se distinguen correctamente (pruebas con ejemplos).
- Un log vacío no rompe el programa.
- La memoria usada no crece con el tamaño del archivo (generador).

### Extensiones
Detectar posible fuerza bruta (muchos 401 desde una IP); salida en JSON; filtrar por rango de fechas.

---

## Proyecto 14: CLI de notas con SQLite
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Persistir con una base de datos real y escribir SQL seguro.

### Requisitos funcionales
- RF1. Subcomandos: `add`, `list`, `search`, `delete`, `tag`.
- RF2. Tablas `notas` y `etiquetas` con relación.
- RF3. Búsqueda por texto y por etiqueta.
- RF4. Consultas siempre parametrizadas.
- RF5. Crea la base y las tablas si no existen.

### Conceptos de Python
`sqlite3`, SQL básico (CREATE, INSERT, SELECT, UPDATE, DELETE, JOIN), `argparse` con subcomandos, gestores de contexto.

### Dependencias
Ninguna.

### Estructura de archivos
```
notas/
├── notas/
│   ├── __init__.py
│   ├── cli.py
│   ├── db.py          # conexión y esquema
│   └── repositorio.py # operaciones CRUD
├── schema.sql
└── tests/test_repositorio.py
```

### Criterios de aceptación y pruebas
- Pruebas con base en memoria (`:memory:`).
- Un texto como `'; DROP TABLE notas; --` se guarda como texto, sin efecto.
- Borrar una nota elimina sus relaciones.

### Extensiones
Exportar a Markdown; relación muchos a muchos entre notas y etiquetas; migraciones de esquema simples.

---

## Proyecto 15: Tres en raya con IA (minimax)
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Dominar recursión con un algoritmo clásico de juegos.

### Requisitos funcionales
- RF1. Tablero 3x3, jugador contra IA.
- RF2. Detecta victoria, empate y jugadas inválidas.
- RF3. La IA usa minimax y nunca pierde.
- RF4. La lógica del juego está separada de la interfaz.
- RF5. Elegir quién empieza.

### Conceptos de Python
Listas 2D, recursión, type hints, separación de responsabilidades.

### Dependencias
Ninguna.

### Estructura de archivos
```
tres_en_raya/
├── main.py
├── tres_en_raya/
│   ├── __init__.py
│   ├── tablero.py   # estado y reglas
│   ├── ia.py        # minimax
│   └── interfaz.py
└── tests/
    ├── test_tablero.py
    └── test_ia.py
```

### Criterios de aceptación y pruebas
- Tableros armados a mano: victoria por fila, columna, diagonal y empate.
- La IA bloquea una victoria inminente del rival.
- La IA no pierde en 100 partidas contra jugadas aleatorias.

### Extensiones
Poda alfa-beta y comparación de tiempos; tablero 4x4; versión visual con `tkinter` o `pygame`.

---

## Proyecto 16: Análisis de datos con pandas
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Analizar un dataset real y comunicar conclusiones con gráficos.

### Requisitos funcionales
- RF1. Cargar un CSV de datos abiertos (deportes, clima, películas, etc.).
- RF2. Limpiar nulos, tipos y duplicados, documentando cada decisión.
- RF3. Responder 5 preguntas concretas con `groupby` y agregaciones.
- RF4. Generar 4 o más gráficos con título, ejes y leyenda.
- RF5. Escribir conclusiones en el README.

### Conceptos de Python
Entorno virtual con `requirements.txt`, DataFrames, filtrado, `groupby`, funciones de limpieza.

### Dependencias
`pandas`, `matplotlib` (opcional: `seaborn`).

### Estructura de archivos
```
analisis_datos/
├── data/
│   ├── raw/         # CSV original, nunca se modifica
│   └── procesado/
├── src/
│   ├── limpieza.py
│   ├── analisis.py
│   └── graficos.py
├── figuras/
├── main.py
└── requirements.txt
```

### Criterios de aceptación y pruebas
- El script corre desde cero en un entorno nuevo con `pip install -r requirements.txt`.
- El archivo original en `raw/` no se altera.
- Cada gráfico se guarda como imagen.

### Extensiones
Informe en HTML; gráfico interactivo con `plotly`; limpiar un dataset deliberadamente sucio.

---

## Proyecto 17: Web scraper de catálogo
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Extraer datos de la web de forma ética y robusta.

### Requisitos funcionales
- RF1. Recorre todas las páginas del catálogo de `books.toscrape.com` (sitio hecho para practicar).
- RF2. Extrae título, precio, valoración y disponibilidad.
- RF3. Pausa entre peticiones y `User-Agent` propio.
- RF4. Reintenta ante errores de red; una página caída no detiene el proceso.
- RF5. Guarda los resultados en CSV.

### Conceptos de Python
HTTP, selectores CSS, paginación, manejo de excepciones de red, `robots.txt`.

### Dependencias
`requests`, `beautifulsoup4`.

### Estructura de archivos
```
scraper_libros/
├── main.py
├── scraper/
│   ├── __init__.py
│   ├── cliente.py     # peticiones, reintentos, pausas
│   └── parser.py      # extrae datos del HTML
├── data/salida.csv
├── tests/
│   ├── fixtures/pagina_ejemplo.html
│   └── test_parser.py
└── requirements.txt
```

### Criterios de aceptación y pruebas
- El parser se prueba con HTML guardado, sin conexión a internet.
- Un 404 se registra y el scraper continúa.
- Se descargan todas las páginas y el CSV no tiene duplicados.

### Extensiones
Guardar en SQLite; detectar cambios de precio entre ejecuciones; descargar las portadas.

---

## Proyecto 18: Pomodoro con GUI (Tkinter)
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Programar con eventos y estado en una interfaz gráfica.

### Requisitos funcionales
- RF1. Temporizador de 25 min de trabajo y 5 de descanso (configurables).
- RF2. Botones Iniciar, Pausar y Reiniciar.
- RF3. La ventana nunca se congela.
- RF4. Cambia automáticamente entre trabajo y descanso (descanso largo cada 4 ciclos).
- RF5. Guarda las sesiones completadas en un archivo.

### Conceptos de Python
`tkinter`, `after()`, programación orientada a eventos, clases, máquina de estados.

### Dependencias
Ninguna (`tkinter` viene con Python en la mayoría de instalaciones).

### Estructura de archivos
```
pomodoro/
├── main.py
├── pomodoro/
│   ├── __init__.py
│   ├── logica.py      # estados y cuenta regresiva, sin tkinter
│   ├── ventana.py     # interfaz
│   └── registro.py    # guardado de sesiones
└── tests/test_logica.py
```

### Criterios de aceptación y pruebas
- La lógica del temporizador se prueba sin abrir ventanas.
- Pausar y reanudar conserva el tiempo restante.
- Tras 4 ciclos de trabajo viene un descanso largo.

### Extensiones
Notificación sonora; gráfico semanal de sesiones; modo oscuro.

---

## Proyecto 19: Buscador de rutas en laberinto
**Nivel:** Intermedio · **Tiempo:** 10-15 h

### Objetivos
Aprender grafos y algoritmos de búsqueda.

### Requisitos funcionales
- RF1. Carga un laberinto desde un `.txt` (`#` pared, `S` inicio, `E` fin).
- RF2. Implementa BFS y A*.
- RF3. Dibuja el camino encontrado en consola.
- RF4. Muestra la longitud de la ruta y los nodos explorados por cada algoritmo.
- RF5. Informa si no existe camino.

### Conceptos de Python
Matrices como grafos, `collections.deque`, `heapq`, clases pequeñas, type hints.

### Dependencias
Ninguna.

### Estructura de archivos
```
laberinto/
├── main.py
├── laberinto/
│   ├── __init__.py
│   ├── mapa.py        # carga y vecinos
│   ├── bfs.py
│   ├── astar.py
│   └── dibujo.py
├── laberintos/
│   ├── simple.txt
│   └── sin_salida.txt
└── tests/test_busqueda.py
```

### Criterios de aceptación y pruebas
- BFS y A* devuelven rutas de la misma longitud.
- `sin_salida.txt` produce "no hay camino".
- A* explora igual o menos nodos que BFS en el laberinto de ejemplo.

### Extensiones
Generar laberintos aleatorios; animación con `pygame`; terrenos con distinto costo (Dijkstra).

---

## Proyecto 20: Generador de informes Excel
**Nivel:** Intermedio · **Tiempo:** 8-12 h

### Objetivos
Automatizar un flujo de trabajo de oficina de principio a fin.

### Requisitos funcionales
- RF1. Lee varios CSV de ventas de una carpeta.
- RF2. Los une y limpia (fechas, tipos, nulos).
- RF3. Genera un `.xlsx` con hojas: Datos, Resumen por producto, Resumen mensual.
- RF4. Formato profesional: encabezados con estilo, anchos de columna, formato de moneda.
- RF5. Incluye al menos un gráfico nativo de Excel.

### Conceptos de Python
Funciones con tipado, configuración con archivo `.toml` o `.ini`, agregaciones con pandas.

### Dependencias
`pandas`, `openpyxl`.

### Estructura de archivos
```
informes_excel/
├── main.py
├── informes/
│   ├── __init__.py
│   ├── lectura.py
│   ├── transformacion.py
│   └── excel.py
├── config.toml
├── entrada/       # CSV de ejemplo
├── salida/
└── tests/test_transformacion.py
```

### Criterios de aceptación y pruebas
- Una sola orden genera el informe completo.
- Una prueba abre el `.xlsx` generado y verifica nombres de hojas y totales.
- Un CSV con columnas faltantes da un error claro.

### Extensiones
Informe en PDF; ejecución programada semanal; plantilla configurable.

---

# 🔴 NIVEL AVANZADO

---

## Proyecto 21: API REST con FastAPI
**Nivel:** Avanzado · **Tiempo:** 12-18 h

### Objetivos
Construir un backend profesional y probado.

### Requisitos funcionales
- RF1. CRUD de tareas, con usuarios y etiquetas.
- RF2. Validación de datos con modelos y respuestas con códigos HTTP correctos.
- RF3. Paginación, filtrado y orden en el listado.
- RF4. Base de datos SQLite con ORM.
- RF5. Documentación automática en `/docs`.

### Conceptos de Python
REST, inyección de dependencias, arquitectura por capas, ORM, tests de API.

### Dependencias
`fastapi`, `uvicorn`, `sqlalchemy`, `pytest`, `httpx` (para `TestClient`).

### Estructura de archivos
```
api_tareas/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py      # tablas
│   ├── schemas.py     # validación
│   ├── crud.py
│   └── routers/
│       ├── tareas.py
│       └── usuarios.py
├── tests/
│   ├── conftest.py    # base de pruebas independiente
│   └── test_tareas.py
└── requirements.txt
```

### Criterios de aceptación y pruebas
- 15 o más pruebas con caso feliz y de error (404, 422).
- La base de pruebas es independiente de la real.
- `GET /tareas?page=2&limit=10` pagina correctamente.

### Extensiones
Autenticación JWT; migraciones con `alembic`; contenedor Docker.

---

## Proyecto 22: Panel del clima con API pública
**Nivel:** Avanzado · **Tiempo:** 10-15 h

### Objetivos
Consumir APIs externas con resiliencia y concurrencia básica.

### Requisitos funcionales
- RF1. Consulta el clima de varias ciudades en paralelo (Open-Meteo, sin clave).
- RF2. Muestra una tabla en consola con temperatura, viento y pronóstico.
- RF3. Caché con expiración (por ejemplo, 10 minutos).
- RF4. Reintentos con espera creciente ante fallos.
- RF5. Sin red, muestra el último dato guardado indicando su antigüedad.

### Conceptos de Python
`async/await`, `asyncio.gather`, caché con TTL, *backoff* exponencial, mocks en pruebas.

### Dependencias
`httpx`, `rich`, `pytest`, `pytest-asyncio`, `respx`.

### Estructura de archivos
```
clima/
├── main.py
├── clima/
│   ├── __init__.py
│   ├── cliente.py     # peticiones y reintentos
│   ├── cache.py
│   ├── modelos.py
│   └── vista.py       # tabla con rich
├── cache/
└── tests/
    ├── test_cache.py
    └── test_cliente.py
```

### Criterios de aceptación y pruebas
- Las pruebas no usan internet (respuestas simuladas).
- Una segunda consulta dentro del TTL no hace petición.
- Con N ciudades, el tiempo total es menor que la suma secuencial.

### Extensiones
Histórico en SQLite con gráficos; alertas por umbrales; segunda API (por ejemplo, sismos).

---

## Proyecto 23: Acortador de URLs con Flask
**Nivel:** Avanzado · **Tiempo:** 15-20 h

### Objetivos
Entender el ciclo web completo: sesiones, plantillas y seguridad.

### Requisitos funcionales
- RF1. Registro e inicio de sesión de usuarios.
- RF2. Crear, listar, editar y borrar enlaces propios.
- RF3. Código corto único (base62) y redirección `/<codigo>`.
- RF4. Contador de visitas por enlace.
- RF5. Contraseñas con hash y protección CSRF.

### Conceptos de Python
*Application factory*, *blueprints*, Jinja2, sesiones, hash de contraseñas, SQLAlchemy.

### Dependencias
`flask`, `flask-sqlalchemy`, `flask-wtf`, `pytest`.

### Estructura de archivos
```
acortador/
├── app/
│   ├── __init__.py    # create_app()
│   ├── models.py
│   ├── auth/
│   │   ├── routes.py
│   │   └── forms.py
│   ├── enlaces/
│   │   ├── routes.py
│   │   └── codigos.py
│   └── templates/
│       ├── base.html
│       ├── login.html
│       └── enlaces.html
├── tests/
│   ├── conftest.py
│   └── test_enlaces.py
├── config.py
└── run.py
```

### Criterios de aceptación y pruebas
- Sin login, las rutas privadas redirigen al login.
- Un usuario no puede editar enlaces ajenos.
- Dos enlaces nunca comparten código.
- Las contraseñas no aparecen en texto plano en la base.

### Extensiones
Expiración de enlaces; estadísticas con gráfico; límite de peticiones por usuario.

---

## Proyecto 24: Estructuras de datos desde cero
**Nivel:** Avanzado · **Tiempo:** 12-18 h

### Objetivos
Entender por dentro lo que Python ofrece hecho.

### Requisitos funcionales
- RF1. Implementar: lista enlazada, pila, cola, árbol binario de búsqueda, tabla hash con encadenamiento y *heap*.
- RF2. Cada estructura soporta `len()`, iteración (`for`) y `in` cuando corresponda.
- RF3. Type hints genéricos y docstrings con complejidad de cada operación.
- RF4. Pruebas comparando contra las estructuras nativas.
- RF5. Un informe con tiempos medidos de operaciones.

### Conceptos de Python
Métodos especiales (`__iter__`, `__len__`, `__getitem__`, `__contains__`), iteradores, genéricos con `typing`, `timeit`.

### Dependencias
`pytest` (opcional: `hypothesis`).

### Estructura de archivos
```
estructuras/
├── estructuras/
│   ├── __init__.py
│   ├── lista_enlazada.py
│   ├── pila.py
│   ├── cola.py
│   ├── bst.py
│   ├── tabla_hash.py
│   └── heap.py
├── benchmarks/medir.py
└── tests/
    ├── test_lista_enlazada.py
    └── ...
```

### Criterios de aceptación y pruebas
- Con datos aleatorios, cada estructura se comporta igual que su equivalente nativo.
- El BST con datos ordenados se degrada, y el informe lo muestra.
- Todas las estructuras tienen pruebas de casos vacíos.

### Extensiones
Árbol AVL; recorridos *in/pre/post-order* como generadores; pruebas por propiedades con `hypothesis`.

---

## Proyecto 25: Motor de búsqueda TF-IDF
**Nivel:** Avanzado · **Tiempo:** 15-20 h

### Objetivos
Modelar y resolver un problema de recuperación de información.

### Requisitos funcionales
- RF1. Indexa todos los `.txt` de una carpeta.
- RF2. Normaliza texto: minúsculas, tokenización, stopwords.
- RF3. Construye un índice invertido y calcula TF-IDF.
- RF4. Devuelve los K documentos más relevantes ordenados por similitud coseno.
- RF5. Guarda el índice en disco para no reindexar.

### Conceptos de Python
Generadores, composición de funciones, serialización, *profiling*, diseño modular.

### Dependencias
Ninguna obligatoria (opcional para comparar: `scikit-learn`).

### Estructura de archivos
```
buscador/
├── buscador/
│   ├── __init__.py
│   ├── texto.py       # normalización
│   ├── indice.py      # índice invertido
│   ├── ranking.py     # TF-IDF y coseno
│   └── cli.py
├── corpus/            # documentos de ejemplo
└── tests/
    ├── test_texto.py
    └── test_ranking.py
```

### Criterios de aceptación y pruebas
- Corpus pequeño con resultados esperados calculados a mano.
- Indexa 500 o más documentos en un tiempo razonable.
- Recargar el índice da los mismos resultados.

### Extensiones
Resaltar términos encontrados; frases entre comillas; comparar contra `scikit-learn`.

---

## Proyecto 26: Intérprete de mini-lenguaje
**Nivel:** Avanzado · **Tiempo:** 18-25 h

### Objetivos
Comprender cómo se construyen los lenguajes de programación.

### Requisitos funcionales
- RF1. Tokenizador para números, operadores, identificadores y paréntesis.
- RF2. Parser descendente recursivo con precedencia correcta.
- RF3. Árbol de sintaxis abstracta (AST) y evaluador.
- RF4. Variables, `if` y `while`.
- RF5. Errores con línea y columna.

### Conceptos de Python
Enumeraciones, clases abstractas, recursión mutua, excepciones propias, `match`/`case`.

### Dependencias
Ninguna.

### Estructura de archivos
```
minilang/
├── minilang/
│   ├── __init__.py
│   ├── tokens.py
│   ├── lexer.py
│   ├── ast_nodos.py
│   ├── parser.py
│   ├── evaluador.py
│   └── errores.py
├── repl.py
├── ejemplos/*.ml
└── tests/
    ├── test_lexer.py
    ├── test_parser.py
    └── test_evaluador.py
```

### Criterios de aceptación y pruebas
- `2 + 3 * (4 - 1)` evalúa a `11`.
- Un programa con `while` calcula un factorial correctamente.
- Un error de sintaxis indica línea y columna.

### Extensiones
Funciones definidas por el usuario; REPL interactivo con historial; límite de recursión.

---

## Proyecto 27: CLI publicable como paquete
**Nivel:** Avanzado · **Tiempo:** 12-18 h

### Objetivos
Distribuir software con calidad profesional.

### Requisitos funcionales
- RF1. Tomar un proyecto previo (12 o 14, por ejemplo) y convertirlo en paquete.
- RF2. Instalable con `pip install .` y con un comando propio.
- RF3. CLI con `typer` y salida con `rich`.
- RF4. Análisis estático con `ruff` y `mypy` sin errores.
- RF5. Integración continua en GitHub Actions.

### Conceptos de Python
`pyproject.toml`, estructura `src/`, versionado, cobertura, *entry points*.

### Dependencias
`typer`, `rich`, `pytest`, `pytest-cov`, `ruff`, `mypy`, `build`.

### Estructura de archivos
```
mi_paquete/
├── pyproject.toml
├── src/
│   └── mi_paquete/
│       ├── __init__.py
│       ├── cli.py
│       └── nucleo.py
├── tests/
├── .github/workflows/ci.yml
└── CHANGELOG.md
```

### Criterios de aceptación y pruebas
- Se instala y ejecuta en un entorno virtual nuevo.
- Cobertura mayor al 80 %.
- CI en verde con `ruff`, `mypy` y `pytest`.

### Extensiones
Publicar en TestPyPI; documentación con `mkdocs`; *pre-commit hooks*.

---

## Proyecto 28: Predicción con machine learning
**Nivel:** Avanzado · **Tiempo:** 15-20 h

### Objetivos
Aplicar el flujo completo de ML sin autoengañarte.

### Requisitos funcionales
- RF1. Cargar un dataset gratuito (Titanic o Palmer Penguins).
- RF2. Preprocesado dentro de un `Pipeline` (nulos, escalado, codificación).
- RF3. Comparar al menos 3 modelos con validación cruzada.
- RF4. Reportar métricas adecuadas (precisión, recall, F1 o RMSE).
- RF5. Guardar el mejor modelo y un script que prediga para datos nuevos.

### Conceptos de Python
Reproducibilidad (semillas), separación entrenamiento/prueba, serialización de modelos, funciones con tipado.

### Dependencias
`scikit-learn`, `pandas`, `joblib`, `matplotlib`, `pytest`.

### Estructura de archivos
```
ml_proyecto/
├── data/
├── src/
│   ├── datos.py
│   ├── pipeline.py
│   ├── entrenar.py
│   └── predecir.py
├── modelos/
├── informes/metricas.md
└── tests/test_pipeline.py
```

### Criterios de aceptación y pruebas
- Misma semilla, mismos resultados.
- El conjunto de prueba nunca se usa para ajustar preprocesado ni modelo.
- El script de predicción acepta un CSV nuevo y devuelve resultados.

### Extensiones
Ajuste de hiperparámetros; importancia de variables; interfaz con `streamlit`.

---

## Proyecto 29: Pipeline ETL concurrente
**Nivel:** Avanzado · **Tiempo:** 15-22 h

### Objetivos
Entender la concurrencia y elegir la herramienta correcta.

### Requisitos funcionales
- RF1. Extraer datos de `quotes.toscrape.com`, transformarlos y cargarlos en SQLite.
- RF2. Tres versiones: secuencial, con hilos y con `asyncio`.
- RF3. Informe comparativo de tiempos.
- RF4. Idempotente: correrlo dos veces no duplica datos.
- RF5. Logging estructurado y fallos aislados (un error no tumba todo).

### Conceptos de Python
`threading`, `asyncio`, `concurrent.futures`, colas, productor/consumidor, idempotencia.

### Dependencias
`httpx`, `beautifulsoup4`, `schedule`, `pytest`, `pytest-asyncio`.

### Estructura de archivos
```
etl/
├── etl/
│   ├── __init__.py
│   ├── extraer.py
│   ├── transformar.py
│   ├── cargar.py
│   ├── secuencial.py
│   ├── con_hilos.py
│   └── con_asyncio.py
├── benchmarks/comparar.py
├── data/etl.db
└── tests/
```

### Criterios de aceptación y pruebas
- Dos ejecuciones seguidas dejan el mismo contenido en la base.
- Un fallo en una petición se registra y el resto continúa.
- El informe muestra que las versiones concurrentes son más rápidas en E/S.

### Extensiones
Reintentos con *dead-letter queue*; versión con `multiprocessing` para una tarea de CPU; ejecución periódica.

---

## Proyecto 30: Proyecto final integrador
**Nivel:** Avanzado · **Tiempo:** 30-50 h

### Objetivos
Diseñar, construir y presentar un producto completo.

### Requisitos funcionales
- RF1. Resolver un problema real tuyo (seguimiento de hábitos o finanzas, gestor de recetas, repetición espaciada, etc.).
- RF2. Documento de requisitos propio de una página antes de programar.
- RF3. Arquitectura por capas con justificación de cada dependencia.
- RF4. Pruebas unitarias y de integración, con más del 80 % de cobertura.
- RF5. Instalación en un entorno limpio con 3 comandos o menos.

### Conceptos de Python
Todo lo anterior, aplicado según tu diseño: POO, tipado, pruebas, persistencia, empaquetado.

### Dependencias
A tu elección entre lo ya usado (por ejemplo, `fastapi` + `sqlalchemy` + `streamlit`, o `flask`). Cada una justificada en el README.

### Estructura de archivos (referencia)
```
proyecto_final/
├── README.md          # problema, arquitectura, decisiones, capturas
├── docs/requisitos.md
├── pyproject.toml
├── src/proyecto/
│   ├── dominio/       # reglas de negocio puras
│   ├── persistencia/
│   ├── servicios/
│   └── interfaz/      # API, CLI o web
├── tests/
│   ├── unitarias/
│   └── integracion/
└── .github/workflows/ci.yml
```

### Criterios de aceptación y pruebas
- Otra persona instala y usa el programa solo con el README.
- CI en verde.
- La capa de dominio se prueba sin base de datos ni red.

### Extensiones
Docker; despliegue gratuito; pedir a alguien que lo pruebe y registrar sus *issues*.

---

## Apéndice A: Plan de estudio flexible (30 semanas)

| Semanas | Bloque | Ritmo sugerido |
|---|---|---|
| 1-10 | Principiante (1 proyecto por semana) | 4-6 h/semana |
| 11-20 | Intermedio (1 proyecto por semana) | 6-9 h/semana |
| 21-30 | Avanzado (1 proyecto por semana; 2 si hace falta) | 8-12 h/semana |

Reglas:
- Con poco tiempo, hacé solo los requisitos funcionales y dejá las extensiones para después.
- Si un proyecto te atasca más de 3 días, reducilo a su versión mínima y avanzá.
- Cada 10 proyectos, dedicá una semana a repasar: rehacé el que más te costó sin mirar tu código anterior.

## Apéndice B: Checklist de cierre para cualquier proyecto

- [ ] Cumple todos los requisitos funcionales (RF).
- [ ] Pasan las pruebas de los criterios de aceptación.
- [ ] Código con PEP 8 y nombres claros.
- [ ] README con instalación y uso.
- [ ] Commit final con un mensaje descriptivo.
- [ ] Probado en un entorno virtual nuevo.
- [ ] Respondí las preguntas de autoevaluación del proyecto (están en la lista anterior de este chat).
