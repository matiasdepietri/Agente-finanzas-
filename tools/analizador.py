import pandas as pd

def analizar_ventas(pregunta: str):
    df = pd.read_excel("data/ventas.xlsx")
    
    total_ventas = df["ventas"].sum()
    mejor_mes = df.loc[df["ventas"].idxmax(), "mes"]
    peor_mes = df.loc[df["ventas"].idxmin(), "mes"]
    promedio_ventas = df["ventas"].mean()
    total_unidades = df["unidades"].sum()
    
    resumen = f"""
    Datos de ventas disponibles:
    - Total ventas: ${total_ventas:,}
    - Mejor mes: {mejor_mes}
    - Peor mes: {peor_mes}
    - Promedio mensual: ${promedio_ventas:,.0f}
    - Total unidades vendidas: {total_unidades}
    
    Detalle por mes:
    {df.to_string(index=False)}
    """
    
    return resumen