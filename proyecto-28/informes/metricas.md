# Métricas

Generado por `python -m src.entrenar` con semilla 42. La clase positiva es "sobrevivió".

## Comparación de modelos

Promedio de una validación cruzada de 5 particiones, solo con los datos de entrenamiento. En F1 se agrega el desvío estándar entre particiones.

| Modelo | Precisión | Recall | F1 | Accuracy |
|---|---|---|---|---|
| Gradient boosting | 0.813 | 0.714 | 0.758 ± 0.038 | 0.824 |
| Random forest | 0.809 | 0.696 | 0.748 ± 0.023 | 0.820 |
| Regresión logística | 0.753 | 0.703 | 0.726 ± 0.034 | 0.796 |
| Referencia (clase mayoritaria) | 0.000 | 0.000 | 0.000 ± 0.000 | 0.617 |

## Modelo elegido: Gradient boosting

Es el de mayor F1 promedio. Si la ventaja sobre otro modelo es menor que el desvío, la diferencia puede deberse al azar.

Resultado en el conjunto de prueba (179 pasajeros que no intervinieron en ninguna decisión):

| Precisión | Recall | F1 | Accuracy |
|---|---|---|---|
| 0.789 | 0.652 | 0.714 | 0.799 |

- De los 57 pasajeros que el modelo dio por sobrevivientes, 45 lo eran.
- De los 69 sobrevivientes reales, el modelo encontró 45.

![Matriz de confusión](matriz_confusion.png)
