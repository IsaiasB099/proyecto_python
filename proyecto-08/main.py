"""Libreta de contactos en consola."""

from pathlib import Path

from almacenamiento import ArchivoCorruptoError, Contactos, cargar, guardar

# Se arma a partir de la ubicación de este archivo para usar siempre la misma
# libreta, sin importar desde qué carpeta se corra el programa.
RUTA_CONTACTOS = Path(__file__).parent / "contactos.json"

MENU = """
1. Agregar
2. Buscar
3. Listar todos
4. Editar
5. Eliminar
6. Salir"""


def buscar_exacto(contactos: Contactos, nombre: str) -> str | None:
    """Devuelve el nombre tal como está guardado, o None si no existe."""
    # Las claves distinguen mayúsculas, así que "ana" no encontraría a "Ana".
    for guardado in contactos:
        if guardado.casefold() == nombre.casefold():
            return guardado
    return None


def buscar_parcial(contactos: Contactos, texto: str) -> Contactos:
    """Devuelve los contactos cuyo nombre contiene el texto."""
    return {
        nombre: datos
        for nombre, datos in contactos.items()
        if texto.casefold() in nombre.casefold()
    }


def validar_nombre(
    contactos: Contactos, texto: str, actual: str | None = None
) -> str:
    """Devuelve el nombre limpio. Lanza ValueError si está vacío o repetido.

    `actual` es el contacto que se está editando, si lo hay.
    """
    # split + join también unifica los espacios repetidos entre palabras.
    nombre = " ".join(texto.split())
    if not nombre:
        raise ValueError("El nombre no puede estar vacío.")
    existente = buscar_exacto(contactos, nombre)
    # Al editar, coincidir con uno mismo es válido: permite pasar "ana" a "Ana".
    if existente is not None and existente != actual:
        raise ValueError(f"Ya existe un contacto llamado '{existente}'.")
    return nombre


def mostrar(contactos: Contactos) -> None:
    """Muestra los contactos ordenados por nombre."""
    for nombre in sorted(contactos, key=str.casefold):
        datos = contactos[nombre]
        print(f"- {nombre}")
        print(f"    Teléfono: {datos['telefono'] or '-'}")
        print(f"    Correo:   {datos['correo'] or '-'}")


def pedir_existente(contactos: Contactos) -> str:
    """Pide un nombre completo. Lanza ValueError si no está en la libreta."""
    texto = " ".join(input("Nombre completo del contacto: ").split())
    nombre = buscar_exacto(contactos, texto)
    if nombre is None:
        raise ValueError(f"No hay ningún contacto llamado '{texto}'.")
    return nombre


def agregar(contactos: Contactos) -> None:
    """Pide los datos de un contacto nuevo y lo guarda."""
    nombre = validar_nombre(contactos, input("Nombre: "))
    telefono = input("Teléfono: ").strip()
    correo = input("Correo: ").strip()
    nuevos = contactos | {nombre: {"telefono": telefono, "correo": correo}}
    actualizar(contactos, nuevos)
    print(f"Se agregó a '{nombre}'.")


def buscar(contactos: Contactos) -> None:
    """Pide un texto y muestra los contactos que coinciden."""
    texto = input("Nombre o parte del nombre: ").strip()
    if not texto:
        # El texto vacío está contenido en todos los nombres.
        raise ValueError("Escribí algo para buscar.")
    encontrados = buscar_parcial(contactos, texto)
    if encontrados:
        mostrar(encontrados)
    else:
        print("No hay coincidencias.")


def listar(contactos: Contactos) -> None:
    """Muestra toda la libreta."""
    if contactos:
        mostrar(contactos)
    else:
        print("La libreta está vacía.")


def editar(contactos: Contactos) -> None:
    """Cambia los datos de un contacto. Enter conserva el valor actual."""
    actual = pedir_existente(contactos)
    datos = contactos[actual]
    print("Enter para dejar el valor como está.")
    nombre = validar_nombre(
        contactos, input(f"Nombre [{actual}]: ").strip() or actual, actual
    )
    telefono = input(f"Teléfono [{datos['telefono']}]: ").strip()
    correo = input(f"Correo [{datos['correo']}]: ").strip()
    # El nombre es la clave y una clave no se puede modificar: se arma la
    # libreta sin el contacto viejo y se agrega el editado.
    nuevos = {clave: valor for clave, valor in contactos.items() if clave != actual}
    nuevos[nombre] = {
        "telefono": telefono or datos["telefono"],
        "correo": correo or datos["correo"],
    }
    actualizar(contactos, nuevos)
    print(f"Se actualizó a '{nombre}'.")


def eliminar(contactos: Contactos) -> None:
    """Borra un contacto, previa confirmación."""
    nombre = pedir_existente(contactos)
    respuesta = input(f"¿Eliminar a '{nombre}'? [s/N]: ").strip().lower()
    if respuesta not in ("s", "si", "sí"):
        print("No se eliminó nada.")
        return
    nuevos = {clave: valor for clave, valor in contactos.items() if clave != nombre}
    actualizar(contactos, nuevos)
    print(f"Se eliminó a '{nombre}'.")


def actualizar(contactos: Contactos, nuevos: Contactos) -> None:
    """Guarda la libreta nueva y después la aplica en memoria."""
    # En este orden, si falla el guardado la memoria sigue igual que el disco.
    guardar(RUTA_CONTACTOS, nuevos)
    contactos.clear()
    contactos.update(nuevos)


def main() -> None:
    """Carga la libreta y atiende el menú hasta que el usuario salga."""
    try:
        contactos = cargar(RUTA_CONTACTOS)
    except ArchivoCorruptoError as error:
        # Se sale sin seguir: continuar con una libreta vacía haría que el
        # próximo guardado pisara los datos originales.
        print(f"Error: {error}")
        print(f"No se modificó. Corregilo o movelo de lugar: {RUTA_CONTACTOS}")
        return
    except OSError as error:
        print(f"Error: no se pudo abrir la libreta ({error}).")
        return

    acciones = {
        "1": agregar,
        "2": buscar,
        "3": listar,
        "4": editar,
        "5": eliminar,
    }
    print("=== Libreta de contactos ===")
    try:
        while True:
            print(MENU)
            opcion = input("Opción: ").strip()
            if opcion == "6":
                break
            if opcion not in acciones:
                print("Error: elegí una opción del 1 al 6.")
                continue
            try:
                acciones[opcion](contactos)
            except ValueError as error:
                print(f"Error: {error}")
            except OSError as error:
                print(f"Error: no se pudo guardar ({error}).")
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
