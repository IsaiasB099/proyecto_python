"""Unión, limpieza y resúmenes de las ventas."""

from collections.abc import Sequence

import pandas as pd

from informes import ErrorInforme

# Patrones estrictos: "150.000" puede ser 150 o 150 mil según el país. Es mejor
# descartar la fila y avisar que sumar un importe equivocado.
PATRON_CANTIDAD = r"[0-9]{1,9}"
PATRON_PRECIO = r"[0-9]{1,12}(\.[0-9]{1,2})?"


def unir(tablas: Sequence[pd.DataFrame]) -> pd.DataFrame:
    """Junta las tablas de todos los archivos en una sola."""
    return pd.concat(tablas, ignore_index=True)


def _convertir_fechas(texto: pd.Series) -> pd.Series:
    """Convierte AAAA-MM-DD o DD/MM/AAAA; lo demás queda como nulo."""
    # Con formatos explícitos, 03/04 siempre es 3 de abril y nunca 4 de marzo.
    iso = pd.to_datetime(texto, format="%Y-%m-%d", errors="coerce")
    latino = pd.to_datetime(texto, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(latino)


def _convertir_numeros(texto: pd.Series, patron: str) -> pd.Series:
    """Convierte a número los textos que cumplen el patrón; el resto queda nulo."""
    return pd.to_numeric(texto.where(texto.str.fullmatch(patron)), errors="coerce")


def limpiar(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Devuelve las ventas válidas con su total y cuántas filas se descartaron."""
    # Las filas cortas dejan nulos aunque el resto se haya leído como texto.
    texto = df.fillna("").apply(lambda columna: columna.str.strip())
    producto = texto["producto"].str.replace(r"\s+", " ", regex=True)
    limpio = pd.DataFrame(
        {
            "fecha": _convertir_fechas(texto["fecha"]),
            "producto": producto.where(producto != ""),
            "cantidad": _convertir_numeros(texto["cantidad"], PATRON_CANTIDAD),
            "precio_unitario": _convertir_numeros(
                texto["precio_unitario"], PATRON_PRECIO
            ),
        }
    ).dropna()
    limpio = limpio[limpio["cantidad"] > 0]
    if limpio.empty:
        raise ErrorInforme("no quedó ninguna venta válida después de limpiar")

    limpio = limpio.astype({"cantidad": "int64"})
    limpio["total"] = (limpio["cantidad"] * limpio["precio_unitario"]).round(2)
    limpio = limpio.sort_values("fecha", kind="stable").reset_index(drop=True)
    return limpio, len(df) - len(limpio)


def resumir_por_producto(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma unidades e importe por producto, de mayor a menor importe."""
    resumen = ventas.groupby("producto", as_index=False)[["cantidad", "total"]].sum()
    return resumen.sort_values("total", ascending=False, ignore_index=True)


def resumir_por_mes(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma unidades e importe por mes, en orden cronológico."""
    meses = ventas["fecha"].dt.to_period("M").rename("mes")
    resumen = ventas.groupby(meses)[["cantidad", "total"]].sum()
    # Los meses sin ventas aparecen en cero para que el gráfico no los saltee.
    todos = pd.period_range(meses.min(), meses.max(), freq="M", name="mes")
    resumen = resumen.reindex(todos, fill_value=0).reset_index()
    resumen["mes"] = resumen["mes"].astype(str)
    return resumen
