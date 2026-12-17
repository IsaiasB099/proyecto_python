# Proyecto 28: Predicción con machine learning

Predice si un pasajero del Titanic sobrevivió. Compara tres modelos con validación cruzada, guarda el mejor y lo usa para predecir sobre un CSV nuevo.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-28
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Primero hay que entrenar, porque el modelo no se incluye en el repositorio:

```bash
python -m src.entrenar
```

Guarda el modelo en `modelos/modelo.joblib` y el informe en `informes/`. Con `--semilla` se prueba otra separación de los datos.

Después se puede predecir:

```bash
python -m src.predecir data/pasajeros_nuevos.csv                # por pantalla
python -m src.predecir data/pasajeros_nuevos.csv -o salida.csv  # a un archivo
```

El resultado conserva las columnas originales y agrega `prediccion` (1 = sobrevive) y `probabilidad` (de sobrevivir).

El CSV necesita estas columnas, que pueden tener valores vacíos:

| Columna | Contenido |
|---|---|
| `Pclass` | Clase del pasaje: 1, 2 o 3 |
| `Sex` | `male` o `female` |
| `Age` | Edad en años |
| `SibSp` | Hermanos y cónyuge a bordo |
| `Parch` | Padres e hijos a bordo |
| `Fare` | Precio del pasaje |
| `Embarked` | Puerto: `C`, `Q` o `S` |

Un modelo `.joblib` puede ejecutar código al abrirse: usá solo los que hayas entrenado vos. Si actualizás scikit-learn, volvé a entrenar.

## Cómo funciona

1. Se aparta un 20 % de los datos como conjunto de prueba, con la misma proporción de sobrevivientes.
2. Con el 80 % restante se comparan regresión logística, random forest y gradient boosting, en 5 particiones. Gana el mayor F1 promedio. Una referencia que siempre predice la clase mayoritaria marca el mínimo a superar.
3. El ganador se entrena con todo ese 80 % y se mide una sola vez con el conjunto de prueba.

El preprocesado (nulos, escalado y codificación) va dentro del `Pipeline`, así que se ajusta solo con los datos de entrenamiento de cada partición.

## Resultados

Están en [informes/metricas.md](informes/metricas.md). Pueden variar levemente con otra versión de scikit-learn.

## Pruebas

```bash
pytest
```

## Archivos

- `src/datos.py`: carga, validación y separación.
- `src/pipeline.py`: preprocesado y modelos candidatos.
- `src/entrenar.py`: comparación, evaluación e informe.
- `src/predecir.py`: predicción para datos nuevos.
- `data/titanic.csv`: 891 pasajeros, de [datasciencedojo/datasets](https://github.com/datasciencedojo/datasets).
- `data/pasajeros_nuevos.csv`: ejemplo inventado para probar la predicción.
