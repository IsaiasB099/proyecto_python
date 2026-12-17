# Números primos hasta 30
n = 2
while n <= 30 {
    divisor = 2
    es_primo = true
    # Alcanza con probar divisores hasta la raíz cuadrada de n.
    while es_primo and divisor * divisor <= n {
        if n % divisor == 0 {
            es_primo = false
        } else {
            divisor = divisor + 1
        }
    }
    if es_primo { print(n) }
    n = n + 1
}
