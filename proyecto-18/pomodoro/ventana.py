"""Interfaz gráfica del Pomodoro."""

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import ttk

from pomodoro.logica import Configuracion, Estado, Fase, Temporizador, formatear
from pomodoro.registro import guardar_sesion

# Menos de un segundo, para que el reloj no parezca saltearse números.
INTERVALO_MS = 200
MINUTOS_MAXIMOS = 180

COLORES = {
    Fase.TRABAJO: "#b3261e",
    Fase.DESCANSO_CORTO: "#1b6e3c",
    Fase.DESCANSO_LARGO: "#1f5fa8",
}


class Ventana(tk.Tk):
    """Ventana principal: muestra el temporizador y le pasa los clics."""

    def __init__(self, temporizador: Temporizador, ruta_sesiones: Path) -> None:
        super().__init__()
        self.title("Pomodoro")
        self.resizable(False, False)
        self._temporizador = temporizador
        self._ruta = ruta_sesiones
        self._inicio_fase: datetime | None = None

        self._crear_reloj()
        self._crear_botones()
        self._crear_configuracion()
        self._mensaje = ttk.Label(self, foreground="#b3261e", wraplength=320)
        self._mensaje.pack(padx=20, pady=(0, 15))

        self._refrescar()
        self._tick()

    def _crear_reloj(self) -> None:
        self._fase = ttk.Label(self, font=("TkDefaultFont", 16, "bold"))
        self._fase.pack(pady=(20, 0))
        self._tiempo = ttk.Label(self, font=("TkFixedFont", 48, "bold"))
        self._tiempo.pack(padx=40)
        self._ciclos = ttk.Label(self)
        self._ciclos.pack(pady=(0, 10))

    def _crear_botones(self) -> None:
        marco = ttk.Frame(self)
        marco.pack(padx=20, pady=10)
        self._boton_iniciar = ttk.Button(marco, text="Iniciar", command=self._iniciar)
        self._boton_pausar = ttk.Button(marco, text="Pausar", command=self._pausar)
        self._boton_reiniciar = ttk.Button(
            marco, text="Reiniciar", command=self._reiniciar
        )
        for boton in (self._boton_iniciar, self._boton_pausar, self._boton_reiniciar):
            boton.pack(side="left", padx=4)

    def _crear_configuracion(self) -> None:
        marco = ttk.LabelFrame(self, text="Duración en minutos", padding=10)
        marco.pack(padx=20, pady=10, fill="x")
        marco.columnconfigure(0, weight=1)
        config = self._temporizador.config
        valores = {
            "Trabajo": config.trabajo,
            "Descanso corto": config.descanso_corto,
            "Descanso largo": config.descanso_largo,
        }
        self._campos: list[ttk.Spinbox] = []
        for fila, (texto, valor) in enumerate(valores.items()):
            ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="w", pady=2)
            campo = ttk.Spinbox(marco, from_=1, to=MINUTOS_MAXIMOS, width=5)
            campo.set(valor)
            campo.grid(row=fila, column=1)
            self._campos.append(campo)

    def _leer_configuracion(self) -> Configuracion:
        """Lee los campos; lanza ValueError si alguno no es válido."""
        # Se valida acá porque Spinbox limita las flechas, no lo que se escribe.
        try:
            minutos = [int(campo.get()) for campo in self._campos]
        except ValueError:
            minutos = []
        if not minutos or not all(1 <= m <= MINUTOS_MAXIMOS for m in minutos):
            raise ValueError(
                f"Los minutos deben ser números enteros entre 1 y {MINUTOS_MAXIMOS}."
            )
        return Configuracion(*minutos)

    def _iniciar(self) -> None:
        if self._temporizador.estado is Estado.DETENIDO:
            try:
                self._temporizador.configurar(self._leer_configuracion())
            except ValueError as error:
                self._mensaje.config(text=str(error))
                return
            self._inicio_fase = datetime.now()
        self._mensaje.config(text="")
        self._temporizador.iniciar()
        self._refrescar()

    def _pausar(self) -> None:
        self._temporizador.pausar()
        self._refrescar()

    def _reiniciar(self) -> None:
        self._temporizador.reiniciar()
        self._mensaje.config(text="")
        self._refrescar()

    def _tick(self) -> None:
        """Avanza el temporizador y se vuelve a programar."""
        # after() devuelve el control a tkinter entre ticks. Un sleep() acá
        # bloquearía el bucle de eventos y congelaría la ventana.
        self.after(INTERVALO_MS, self._tick)
        if self._temporizador.estado is not Estado.CORRIENDO:
            return
        terminada = self._temporizador.actualizar()
        if terminada is None:
            self._mostrar_tiempo()
            return
        ahora = datetime.now()
        if terminada is Fase.TRABAJO:
            self._guardar(ahora)
        self._inicio_fase = ahora
        self._refrescar()

    def _guardar(self, fin: datetime) -> None:
        assert self._inicio_fase is not None
        try:
            guardar_sesion(
                self._ruta, self._inicio_fase, fin, self._temporizador.config.trabajo
            )
        except OSError as error:
            # Un disco lleno o sin permisos no debería cortar el temporizador.
            self._mensaje.config(text=f"No se pudo guardar la sesión: {error}")

    def _mostrar_tiempo(self) -> None:
        self._tiempo.config(text=formatear(self._temporizador.restante))

    def _refrescar(self) -> None:
        """Ajusta toda la ventana al estado actual del temporizador."""
        estado = self._temporizador.estado
        fase = self._temporizador.fase
        self._mostrar_tiempo()
        self._tiempo.config(foreground=COLORES[fase])
        pausado = estado is Estado.PAUSADO
        self._fase.config(text=f"{fase.value} (en pausa)" if pausado else fase.value)
        self._ciclos.config(text=f"Ciclos completados: {self._temporizador.ciclos}")

        self._boton_iniciar.config(text="Reanudar" if pausado else "Iniciar")
        _habilitar(self._boton_iniciar, estado is not Estado.CORRIENDO)
        _habilitar(self._boton_pausar, estado is Estado.CORRIENDO)
        _habilitar(self._boton_reiniciar, estado is not Estado.DETENIDO)
        for campo in self._campos:
            _habilitar(campo, estado is Estado.DETENIDO)


def _habilitar(widget: ttk.Widget, activo: bool) -> None:
    """Habilita o deshabilita un widget."""
    widget.state(["!disabled" if activo else "disabled"])
