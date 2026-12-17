# Registro de cambios

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las
versiones, [SemVer](https://semver.org/lang/es/).

## [0.1.0] - 2026-12-16

Primera versión como paquete, a partir del proyecto 14.

### Agregado

- Comando `notas`, instalable con `pip`.
- Opción `--version`.
- Listados en tablas.

### Cambiado

- La base se guarda en la carpeta de datos del usuario, no en la carpeta actual.
- La CLI usa `typer` y `rich` en lugar de `argparse` y `print`.
