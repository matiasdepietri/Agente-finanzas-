from tools.analizador import analizar_ventas
from tools.pronostico import pronosticar_ventas
from tools.presupuesto import consultar_presupuesto, consultar_producto
from tools.pedidos import registrar_pedido, listar_pedidos, consultar_pedido, confirmar_pedido, cancelar_pedido 

def saludar(nombre):
    return f"Hola {nombre}, soy tu asistente de analytics."

ROUTER = {
    "saludar": saludar,
    "analizar_ventas": analizar_ventas,
    "pronosticar_ventas": pronosticar_ventas,
    "consultar_presupuesto": consultar_presupuesto,
    "consultar_producto": consultar_producto,
    "registrar_pedido": registrar_pedido,       
    "listar_pedidos": listar_pedidos,
    "consultar_pedido": consultar_pedido,
    "confirmar_pedido": confirmar_pedido,
    "cancelar_pedido": cancelar_pedido,            
}