def crear_memoria():
    return []

def agregar_mensaje(memoria, rol, contenido):
    memoria.append({
        "role": rol,
        "content": contenido
    })