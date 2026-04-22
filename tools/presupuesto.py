import pandas as pd

def consultar_presupuesto(productos_solicitados: str):
    df = pd.read_excel("data/productos.xlsx")
    
    lineas = productos_solicitados.strip().split("\n")
    
    resumen = "PRESUPUESTO\n"
    resumen += "=" * 40 + "\n\n"
    total = 0
    
    for linea in lineas:
        partes = linea.strip().split(",")
        if len(partes) < 2:
            continue
        
        busqueda = partes[0].strip().lower()
        cantidad = int(partes[1].strip())
        
        coincidencias = df[df["producto"].str.lower().str.contains(busqueda)]
        
        if coincidencias.empty:
            resumen += f"- '{busqueda}': producto no encontrado\n"
            continue
        
        producto = coincidencias.iloc[0]
        precio = producto["precio_unitario"]
        minimo_mayorista = producto["minimo_mayorista"]
        
        if cantidad >= minimo_mayorista:
            descuento = producto["descuento_mayorista"]
            tipo = "mayorista"
        else:
            descuento = producto["descuento_minorista"]
            tipo = "minorista"
        
        precio_final = precio * (1 - descuento / 100)
        subtotal = precio_final * cantidad
        total += subtotal
        
        resumen += f"- {producto['producto']}\n"
        resumen += f"  Cantidad: {cantidad} | Precio unitario: ${precio_final:,.2f} ({tipo}, {descuento}% off)\n"
        resumen += f"  Subtotal: ${subtotal:,.2f}\n\n"
    
    resumen += "=" * 40 + "\n"
    resumen += f"TOTAL: ${total:,.2f}\n"
    
    return resumen

def consultar_producto(busqueda: str):
    df = pd.read_excel("data/productos.xlsx")
    
    coincidencias = df[df["producto"].str.lower().str.contains(busqueda.lower())]
    
    if coincidencias.empty:
        return f"No se encontró ningún producto con '{busqueda}'"
    
    texto = "Productos encontrados:\n\n"
    for _, p in coincidencias.iterrows():
        texto += f"- {p['producto']} (cod: {p['codigo']})\n"
        texto += f"  Precio unitario: ${p['precio_unitario']:,.2f}\n"
        texto += f"  Stock disponible: {p['stock']} unidades\n"
        texto += f"  Descuento minorista: {p['descuento_minorista']}% | Mayorista: {p['descuento_mayorista']}% (desde {p['minimo_mayorista']} unidades)\n\n"
    
    return texto