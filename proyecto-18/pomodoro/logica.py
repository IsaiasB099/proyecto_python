"""Máquina de estados del Pomodoro. No depende de tkinter."""

import math
import time
from collections.abc import Callable
from dataclasses import dataclass, fields
from enum import Enum

CICLOS_POR_DESCANSO_LARGO = 4


class Estado(Enum):
    """Qué está haciendo el temporizador."""

    DETENIDO = "detenido"
    CORRIENDO = "corriendo"
    PAUSADO = "pausado"


class Fase(Enum):
    """Qué se está cronometrando."""

    TRABAJO = "Trabajo"
    DESCANSO_CORTO = "Descanso corto"
    DESCANSO_LARGO = "Descanso largo"


@dataclass(frozen=True)
class Configuracion:
    """Duración de cada fase, en minutos."""

    trabajo: int = 25
    descanso_corto: int = 5
    descanso_largo: int = 15

    def __post_init__(self) -> None:
        for campo in fields(self):
            if getattr(self, campo.name) < 1:
                raise ValueError("Cada duración debe ser de al menos 1 minuto.")

    def segundos(self, fase: Fase) -> int:
        """Devuelve la duración de una fase en segundos."""
        minutos = {
            Fase.TRABAJO: self.trabajo,
            Fase.DESCANSO_CORTO: self.descanso_corto,
            Fase.DESCANSO_LARGO: self.descanso_largo,
        }
        return minutos[fase] * 60


class Temporizador:
    """Cuenta regresiva que alterna trabajo y descanso."""

    def __init__(
        self,
        config: Configuracion | None = None,
        reloj: Callable[[], float] = time.monotonic,
    ) -> None:
        # El reloj se recibe como parámetro para que las pruebas lo adelanten
        # sin esperar. Es monotónico: no salta si cambia la hora del sistema.
        self._reloj = reloj
        self._config = config or Configuracion()
        self.reiniciar()

    @property
    def config(self) -> Configuracion:
        """Duraciones en uso."""
        return self._config

    @property
    def restante(self) -> float:
        """Segundos que faltan para terminar la fase."""
        if self.estado is Estado.CORRIENDO:
            return max(0.0, self._fin - self._reloj())
        return self._restante

    def configurar(self, config: Configuracion) -> None:
        """Cambia las duraciones; solo se permite con el temporizador detenido."""
        if self.estado is not Estado.DETENIDO:
            raise RuntimeError("Reiniciá el temporizador antes de configurarlo.")
        self._config = config
        self._restante = float(config.segundos(self.fase))

    def iniciar(self) -> None:
        """Arranca o reanuda la cuenta."""
        if self.estado is Estado.CORRIENDO:
            return
        # Se guarda el instante final en vez de restar 1 por tick: after() se
        # atrasa un poco cada vez y esos atrasos se irían sumando.
        self._fin = self._reloj() + self._restante
        self.estado = Estado.CORRIENDO

    def pausar(self) -> None:
        """Congela el tiempo restante."""
        if self.estado is not Estado.CORRIENDO:
            return
        # Se lee antes de cambiar el estado, porque `restante` depende de él.
        self._restante = self.restante
        self.estado = Estado.PAUSADO

    def reiniciar(self) -> None:
        """Vuelve al primer trabajo, detenido y sin ciclos completados."""
        self.estado = Estado.DETENIDO
        self.fase = Fase.TRABAJO
        self.ciclos = 0
        self._fin = 0.0
        self._restante = float(self._config.segundos(self.fase))

    def actualizar(self) -> Fase | None:
        """Pasa a la fase siguiente si la actual terminó, y devuelve la terminada."""
        if self.estado is not Estado.CORRIENDO or self.restante > 0:
            return None

        terminada = self.fase
        if terminada is Fase.TRABAJO:
            self.ciclos += 1
            toca_largo = self.ciclos % CICLOS_POR_DESCANSO_LARGO == 0
            self.fase = Fase.DESCANSO_LARGO if toca_largo else Fase.DESCANSO_CORTO
        else:
            self.fase = Fase.TRABAJO
        # La fase nueva cuenta desde ahora: si la computadora estuvo trabada,
        # no se saltean fases que la persona nunca vio.
        self._fin = self._reloj() + self._config.segundos(self.fase)
        return terminada


def formatear(segundos: float) -> str:
    """Convierte segundos a MM:SS."""
    # Se redondea hacia arriba para que 00:00 aparezca solo al terminar.
    minutos, resto = divmod(math.ceil(segundos), 60)
    return f"{minutos:02d}:{resto:02d}"
