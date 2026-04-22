import pandas as pd
from prophet import Prophet

def pronosticar_ventas(meses: int):
    df = pd.read_excel("data/ventas.xlsx")
    
    df_prophet = pd.DataFrame({
        "ds": pd.date_range(start="2024-01-01", periods=len(df), freq="MS"),
        "y": df["ventas"]
    })
    
    modelo = Prophet()
    modelo.fit(df_prophet)
    
    futuro = modelo.make_future_dataframe(periods=meses, freq="MS")
    prediccion = modelo.predict(futuro)
    
    resultado = prediccion[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(meses)
    
    texto = f"Pronóstico de ventas para los próximos {meses} meses:\n\n"
    for _, fila in resultado.iterrows():
        texto += f"- {fila['ds'].strftime('%B %Y')}: ${fila['yhat']:,.0f} (entre ${fila['yhat_lower']:,.0f} y ${fila['yhat_upper']:,.0f})\n"
    
    return texto