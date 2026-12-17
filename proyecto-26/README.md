# Proyecto 26: Intérprete de mini-lenguaje

Intérprete de MiniLang, un lenguaje pequeño con variables, `if` y `while`. No usa librerías externas, salvo pytest para las pruebas.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-26
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
python repl.py ejemplos/factorial.ml   # ejecuta un archivo: imprime 120
python repl.py                         # modo interactivo
```

```
>>> 2 + 3 * (4 - 1)
11
>>> x = * 2
Error de sintaxis en línea 1, columna 5: se esperaba una expresión, pero se encontró '*'
    x = * 2
        ^
```

En el modo interactivo, si queda una llave o un paréntesis abierto se piden más líneas; una línea vacía corta la entrada. Ctrl+C interrumpe un bucle y Ctrl+D sale.

## El lenguaje

```
# Comentario
n = 7
if n % 2 == 0 {
    print(0)
} else if n > 5 and not (n == 6) {
    print(n)
} else {
    print(1); print(2)
}
```

- **Valores:** enteros, decimales, `true` y `false`.
- **Sentencias:** se separan con un salto de línea o `;`. Dentro de paréntesis, una expresión puede ocupar varias líneas.
- **Precedencia, de menor a mayor:** `or`, `and`, `not`, comparaciones, `+ -`, `* / %`, signo.
- **Tipos:** los números y los booleanos no se mezclan. `if 5 { }`, `1 + true` y `1 == true` son errores.
- **División:** `/` siempre da un decimal (`6 / 2` es `3.0`).

## Cómo funciona

1. **Lexer:** agrupa los caracteres en tokens, cada uno con su línea y columna.
2. **Parser:** arma el árbol (AST). Hay un método por nivel de precedencia; la gramática completa está al inicio de `parser.py`.
3. **Evaluador:** recorre el árbol y lo ejecuta.

## Limitaciones

- No hay textos, funciones ni `break`.
- Las variables son globales: no hay ámbito por bloque.
- El código muy anidado, o una expresión con muchísimos operadores, da el error "código demasiado anidado".
- En el modo interactivo, `else` debe ir en la misma línea que la `}` anterior.

## Pruebas

```bash
pytest
```

## Archivos

- `minilang/tokens.py`: tipos de token.
- `minilang/lexer.py`: texto a tokens.
- `minilang/ast_nodos.py`: nodos del árbol.
- `minilang/parser.py`: tokens a árbol.
- `minilang/evaluador.py`: ejecución.
- `minilang/errores.py`: errores con posición.
- `repl.py`: ejecución de archivos y modo interactivo.
- `ejemplos/`: factorial, Fibonacci y números primos.
- `tests/`: pruebas.
