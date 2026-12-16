# Proyecto 13: Analizador de logs con regex

Programa de consola que resume el log de un servidor web. Muestra:

- las IPs con más peticiones;
- los errores por hora (estados 4xx y 5xx);
- la cantidad de respuestas de cada código de estado;
- cuántas líneas mal formadas se omitieron.

Lee el archivo línea a línea, así que sirve para logs grandes: la memoria depende de la cantidad de IPs y horas distintas, no del tamaño del archivo.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-13
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python logs.py ejemplo.log --top 5
```

`--top N` indica cuántas IPs mostrar (por defecto, 10). Si hay empate, va primero la que apareció antes en el log.

Códigos de salida: `0` si todo salió bien y `2` si los argumentos no son válidos o el archivo no se puede leer.

## Formato aceptado

Common Log Format, el que usan Apache y Nginx, con o sin los campos referer y user-agent del formato *combined*:

```
192.0.2.10 - - [16/Dec/2026:14:03:21 -0300] "GET /productos HTTP/1.1" 200 2410
```

Una línea se omite si no tiene esa forma o si la IP o la fecha son imposibles. Las líneas vacías se ignoran sin contarlas. Las horas se muestran como figuran en el log, sin convertir la zona horaria.

## Pruebas

```bash
pytest
```

## Archivos

- `logs.py`: argumentos y reporte.
- `parser.py`: regex y generador de registros.
- `estadisticas.py`: conteos y top de IPs.
- `ejemplo.log`: log con datos ficticios.
- `tests/`: pruebas.
