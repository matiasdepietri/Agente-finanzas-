from agent.memory import crear_memoria, agregar_mensaje
from agent.loop import correr_agente

memoria = crear_memoria()
agregar_mensaje(memoria, "system", "Eres un asistente de analytics para empresas. Tenés herramientas para analizar datos y responder preguntas.")

print("Agente listo. Escribí tu mensaje (o 'salir' para terminar):")

while True:
    entrada = input("Vos: ")
    
    if entrada.lower() == "salir":
        break
    
    agregar_mensaje(memoria, "user", entrada)
    respuesta = correr_agente(memoria)
    agregar_mensaje(memoria, "assistant", respuesta)