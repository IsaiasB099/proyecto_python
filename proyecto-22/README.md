# Proyecto 22: Panel del clima

Muestra en la consola la temperatura, el viento y el pronóstico de varias ciudades. Los datos vienen de [Open-Meteo](https://open-meteo.com/), que no pide clave.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-22
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py                                  # ciudades por defecto
python main.py Encarnación "Buenos Aires" Roma  # las que elijas
python main.py Madrid --ttl 30                  # la caché vale 30 minutos
python main.py Madrid --ttl 0                   # pide siempre datos nuevos
```

Si hay varias ciudades con el mismo nombre, se usa la primera que devuelve Open-Meteo. El país aparece en la tabla para poder verificarlo.

## De dónde sale cada dato

| Columna "Dato" | Significado |
|---|---|
| en vivo | Recién consultado |
| caché | Consultado hace menos de 10 minutos (o lo que diga `--ttl`); no usa la red |
| guardado | El servicio falló: es el último dato conocido, con su antigüedad |
| error | El servicio falló y no había nada guardado, o la ciudad no existe |

Los errores de red, los 429 y los 5xx se intentan hasta 3 veces, con esperas de 0,5 s y 1 s. El programa termina con código 1 si ninguna ciudad tuvo datos.

La caché queda en `cache/`, un archivo JSON por ciudad. Se puede borrar sin problema.

## Pruebas

```bash
pytest
```

No usan internet: `respx` simula las respuestas.

## Archivos

- `main.py`: argumentos y arranque.
- `clima/cliente.py`: peticiones, reintentos y concurrencia.
- `clima/cache.py`: caché en disco con expiración.
- `clima/modelos.py`: estructuras de datos.
- `clima/vista.py`: tabla con `rich`.
- `tests/`: pruebas.
