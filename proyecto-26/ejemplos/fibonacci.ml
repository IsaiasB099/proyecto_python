# Primeros 10 números de Fibonacci
a = 0
b = 1
i = 0
while i < 10 {
    print(a)
    siguiente = a + b
    a = b
    b = siguiente
    i = i + 1
}
