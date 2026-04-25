from openai import OpenAI
from dotenv import load_dotenv
from agent.memory import agregar_mensaje
from tools.router import ROUTER
import json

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
            "description": "Calcula precios y totales de un presupuesto SIN guardarlo en la base de datos. Es solo una simulación para cotizar. Si el usuario quiere REGISTRAR/CREAR/GUARDAR el pedido formalmente, usá 'registrar_pedido' en su lugar. Aplica descuentos mayoristas o minoristas según la cantidad.",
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
    },
    {
        "type": "function",
        "function": {
            "name": "registrar_pedido",
            "description": "Registra formalmente una cotización o pedido de venta en la base de datos, asignándole un número correlativo. Usala cuando el usuario diga 'registrar pedido', 'crear cotización', 'armar pedido para cliente X', o cuando quiera dejar asentado un pedido real (no solo calcular precios).",
            "parameters": {
                "type": "object",
                "properties": {
                    "cliente": {
                        "type": "string",
                        "description": "Nombre del cliente que solicita el pedido"
                    },
                    "items": {
                        "type": "array",
                        "description": "Lista de productos con código y cantidad",
                        "items": {
                            "type": "object",
                            "properties": {
                                "codigo": {
                                    "type": "string",
                                    "description": "Identificador del producto. Puede ser el código (ej: P001) O el nombre en singular (ej: 'bulon', 'tornillo 5mm', 'esparrago'). La busqueda es flexible sin importar acentos ni mayusculas."
                                },
                                "cantidad": {
                                    "type": "number",
                                    "description": "Cantidad de unidades solicitadas. Acepta enteros (5) o decimales (4.5) para productos que se venden en medidas fraccionarias como metros o kilos."
                                }
                            },
                            "required": ["codigo", "cantidad"]
                        }
                    },
                    "tipo_documento": {
                        "type": "string",
                        "enum": ["cotizacion", "pedido_venta", "pedido_compra"],
                        "description": "Tipo de documento: 'cotizacion' (por defecto), 'pedido_venta' o 'pedido_compra'"
                    }
                },
                "required": ["cliente", "items"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "listar_pedidos",
            "description": "Devuelve una LISTA resumida (una linea por pedido) de varios pedidos. NO muestra los items internos. Usala cuando el usuario pregunte cosas generales como 'que pedidos hay', 'listame los pedidos de tal cliente', 'mostrame los borradores'. Si el usuario menciona un NUMERO de pedido especifico (PED-0001, PED-0002), usa 'consultar_pedido' en vez de esta.",
            "parameters": {
                "type": "object",
                "properties": {
                    "cliente": {
                        "type": "string",
                        "description": "Nombre del cliente para filtrar (opcional)"
                    },
                    "estado": {
                        "type": "string",
                        "description": "Estado del pedido para filtrar, ej: 'borrador', 'confirmado' (opcional)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_pedido",
            "description": "Muestra el DETALLE COMPLETO de UN pedido especifico, incluyendo todos sus items con cantidades y precios. USALA SIEMPRE que el usuario mencione un numero de pedido concreto (ej: PED-0001, pedido 0002, el PED-3) o pida 'detalle', 'que tiene adentro', 'items del pedido', 'que productos tiene el pedido'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "numero": {
                        "type": "string",
                        "description": "Numero del pedido a consultar (ej: PED-0001)"
                    }
                },
                "required": ["numero"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "confirmar_pedido",
            "description": "Cambia el estado de un pedido de 'borrador' a 'confirmado'. Usala cuando el usuario quiera CONFIRMAR, APROBAR, CERRAR o VALIDAR un pedido especifico (ej: 'confirmame el PED-0001', 'aproba el pedido 0002', 'dale para adelante al PED-3').",
            "parameters": {
                "type": "object",
                "properties": {
                    "numero": {
                        "type": "string",
                        "description": "Numero del pedido a confirmar (ej: PED-0001)"
                    }
                },
                "required": ["numero"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancelar_pedido",
            "description": "Cambia el estado de un pedido a 'cancelado'. Usala cuando el usuario quiera CANCELAR, ANULAR, RECHAZAR o DAR DE BAJA un pedido (ej: 'cancelame el PED-0001', 'anula el pedido 0002', 'dame de baja el PED-3').",
            "parameters": {
                "type": "object",
                "properties": {
                    "numero": {
                        "type": "string",
                        "description": "Numero del pedido a cancelar (ej: PED-0001)"
                    }
                },
                "required": ["numero"]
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
            argumentos = json.loads(herramienta.function.arguments)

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