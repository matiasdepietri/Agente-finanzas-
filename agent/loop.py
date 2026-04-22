from openai import OpenAI
from dotenv import load_dotenv
from agent.memory import agregar_mensaje
from tools.router import ROUTER

load_dotenv()

cliente = OpenAI()

HERRAMIENTAS = [
    {
        "type": "function",
        "function": {
            "name": "saludar",
            "description": "Saluda a una persona por su nombre",
            "parameters": {
                "type": "object",
                "properties": {
                    "nombre": {
                        "type": "string",
                        "description": "El nombre de la persona"
                    }
                },
                "required": ["nombre"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analizar_ventas",
            "description": "Analiza los datos de ventas de la empresa. Usala cuando el usuario pregunte sobre ventas, ingresos, unidades vendidas, mejor o peor mes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pregunta": {
                        "type": "string",
                        "description": "La pregunta del usuario sobre las ventas"
                    }
                },
                "required": ["pregunta"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "pronosticar_ventas",
            "description": "Predice las ventas futuras usando datos históricos. Usala cuando el usuario pregunte por pronósticos, predicciones o ventas futuras.",
            "parameters": {
                "type": "object",
                "properties": {
                    "meses": {
                        "type": "integer",
                        "description": "Cantidad de meses a pronosticar"
                    }
                },
                "required": ["meses"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_producto",
            "description": "Busca un producto por nombre y muestra precio, stock y descuentos disponibles.",
            "parameters": {
                "type": "object",
                "properties": {
                    "busqueda": {
                        "type": "string",
                        "description": "Nombre o parte del nombre del producto a buscar"
                    }
                },
                "required": ["busqueda"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_presupuesto",
            "description": "Arma un presupuesto con varios productos y cantidades. Aplica descuentos mayoristas o minoristas según la cantidad.",
            "parameters": {
                "type": "object",
                "properties": {
                    "productos_solicitados": {
                        "type": "string",
                        "description": "Lista de productos y cantidades en formato: nombre del producto, cantidad. Un producto por línea."
                    }
                },
                "required": ["productos_solicitados"]
            }
        }
    }
]

def correr_agente(memoria):
    mensajes_internos = []
    
    while True:
        respuesta = cliente.chat.completions.create(
            model="gpt-4o",
            messages=memoria + mensajes_internos,
            tools=HERRAMIENTAS
        )

        mensaje = respuesta.choices[0].message
        razon = respuesta.choices[0].finish_reason

        if razon == "tool_calls":
            herramienta = mensaje.tool_calls[0]
            nombre = herramienta.function.name
            argumentos = eval(herramienta.function.arguments)

            print(f"[Herramienta usada]: {nombre} con {argumentos}")

            funcion = ROUTER[nombre]
            resultado = funcion(**argumentos)

            mensajes_internos.append(mensaje)
            mensajes_internos.append({
                "role": "tool",
                "tool_call_id": herramienta.id,
                "content": resultado
            })

        else:
            print(f"Asistente: {mensaje.content}")
            return mensaje.content