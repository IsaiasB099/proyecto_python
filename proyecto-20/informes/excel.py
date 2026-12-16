"""Escritura del informe .xlsx con formato y gráficos."""

from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

HOJA_DATOS = "Datos"
HOJA_PRODUCTO = "Resumen por producto"
HOJA_MENSUAL = "Resumen mensual"

TITULOS = {
    "fecha": "Fecha",
    "producto": "Producto",
    "cantidad": "Cantidad",
    "precio_unitario": "Precio unitario",
    "total": "Total",
    "mes": "Mes",
}
ANCHO_MAXIMO = 50


def _escribir_tabla(
    hoja: Worksheet, df: pd.DataFrame, moneda: str, color: str
) -> None:
    """Escribe la tabla desde A1 con encabezados y formatos."""
    formatos = {
        "fecha": "dd/mm/yyyy",
        "cantidad": "#,##0",
        "precio_unitario": moneda,
        "total": moneda,
    }
    hoja.append([TITULOS[columna] for columna in df.columns])
    for celda in hoja[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor=color)
        celda.alignment = Alignment(horizontal="center", vertical="center")

    for fila in df.itertuples(index=False):
        hoja.append(list(fila))
        for celda, columna in zip(hoja[hoja.max_row], df.columns):
            celda.number_format = formatos.get(columna, "General")
            if isinstance(celda.value, str):
                # Un producto que empieza con "=" es texto, no una fórmula.
                celda.data_type = "s"

    # El encabezado queda visible al desplazarse.
    hoja.freeze_panes = "A2"


def _ajustar_anchos(hoja: Worksheet) -> None:
    """Ajusta cada columna a su contenido; Excel no lo hace solo al abrir."""
    for numero, celdas in enumerate(hoja.iter_cols(), start=1):
        largo = max(_largo_visible(celda.value) for celda in celdas)
        # El margen deja lugar para el símbolo de moneda y la flecha del filtro.
        hoja.column_dimensions[get_column_letter(numero)].width = min(
            largo + 5, ANCHO_MAXIMO
        )


def _largo_visible(valor: object) -> int:
    """Estima cuántos caracteres ocupa un valor ya formateado."""
    if isinstance(valor, date):
        return len("dd/mm/aaaa")
    if isinstance(valor, (int, float)):
        return len(f"{valor:,.2f}")
    return len(str(valor))


def _agregar_fila_total(hoja: Worksheet, df: pd.DataFrame, moneda: str) -> None:
    """Agrega al final la suma de unidades e importes."""
    # Se guarda el valor y no una fórmula: openpyxl no calcula, y quien lea el
    # archivo sin abrirlo en Excel encontraría la celda vacía.
    hoja.append(["TOTAL", int(df["cantidad"].sum()), round(df["total"].sum(), 2)])
    for celda in hoja[hoja.max_row]:
        celda.font = Font(bold=True)
        celda.border = Border(top=Side(style="thin"))
    hoja.cell(hoja.max_row, 2).number_format = "#,##0"
    hoja.cell(hoja.max_row, 3).number_format = moneda


def _agregar_grafico(
    hoja: Worksheet,
    grafico: BarChart | LineChart,
    titulo: str,
    filas: int,
    moneda: str,
    color: str,
) -> None:
    """Grafica la columna Total, sin incluir la fila de la suma."""
    ultima = filas + 1  # la fila 1 es el encabezado
    grafico.add_data(
        Reference(hoja, min_col=3, min_row=1, max_row=ultima), titles_from_data=True
    )
    grafico.set_categories(Reference(hoja, min_col=1, min_row=2, max_row=ultima))
    grafico.title = titulo
    grafico.title.overlay = False
    grafico.legend = None  # con una sola serie, el título ya dice qué se muestra
    grafico.y_axis.number_format = moneda
    grafico.y_axis.scaling.min = 0
    # openpyxl 3.1 puede dejar los ejes ocultos si no se indica lo contrario.
    grafico.x_axis.delete = False
    grafico.y_axis.delete = False
    grafico.width, grafico.height = 20, 10

    serie = grafico.series[0]
    if isinstance(grafico, LineChart):
        serie.smooth = False
        serie.graphicalProperties.line.solidFill = color
        # Con un solo mes no hay línea: el marcador evita un gráfico vacío.
        serie.marker.symbol = "circle"
        serie.marker.graphicalProperties.solidFill = color
    else:
        serie.graphicalProperties.solidFill = color
    hoja.add_chart(grafico, "E2")


def generar_excel(
    ventas: pd.DataFrame,
    por_producto: pd.DataFrame,
    por_mes: pd.DataFrame,
    destino: Path,
    moneda: str,
    color: str,
) -> None:
    """Crea el informe completo y reemplaza el anterior si existe."""
    libro = Workbook()
    datos = libro.active
    datos.title = HOJA_DATOS
    _escribir_tabla(datos, ventas, moneda, color)
    _ajustar_anchos(datos)
    datos.auto_filter.ref = datos.dimensions

    resumenes = [
        (HOJA_PRODUCTO, por_producto, BarChart(), "Ventas por producto"),
        (HOJA_MENSUAL, por_mes, LineChart(), "Ventas por mes"),
    ]
    for nombre, tabla, grafico, titulo in resumenes:
        hoja = libro.create_sheet(nombre)
        _escribir_tabla(hoja, tabla, moneda, color)
        _agregar_fila_total(hoja, tabla, moneda)
        # Después del total, porque la suma puede ser el valor más ancho.
        _ajustar_anchos(hoja)
        _agregar_grafico(hoja, grafico, titulo, len(tabla), moneda, color)

    destino.parent.mkdir(parents=True, exist_ok=True)
    libro.save(destino)
