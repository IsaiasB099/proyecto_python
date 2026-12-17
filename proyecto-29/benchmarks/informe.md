# Comparación de tiempos

Medido el 2026-12-16 con Python 3.14.4 contra quotes.toscrape.com: 10 páginas y las fichas de sus autores, 3 repeticiones por versión y hasta 8 peticiones simultáneas en las concurrentes.

| Versión | Mediana (s) | Mínimo (s) | Máximo (s) | Aceleración |
|---|---:|---:|---:|---:|
| secuencial | 11.31 | 10.95 | 11.32 | 1.0x |
| hilos | 1.97 | 1.96 | 1.98 | 5.8x |
| asyncio | 2.02 | 1.94 | 2.05 | 5.6x |

La aceleración es la mediana secuencial dividida por la de cada versión. Los tiempos dependen de la red y cambian en cada medición.
