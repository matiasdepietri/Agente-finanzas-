import pandas as pd
import random

random.seed(42)

meses = [
    "2023-01", "2023-02", "2023-03", "2023-04", "2023-05", "2023-06",
    "2023-07", "2023-08", "2023-09", "2023-10", "2023-11", "2023-12",
    "2024-01", "2024-02", "2024-03", "2024-04", "2024-05", "2024-06",
    "2024-07", "2024-08", "2024-09", "2024-10", "2024-11", "2024-12"
]

estacionalidad = [0.75, 0.70, 0.85, 0.90, 0.95, 1.00,
                  0.95, 0.90, 1.00, 1.05, 1.20, 1.50,
                  0.75, 0.72, 0.87, 0.92, 0.97, 1.02,
                  0.97, 0.92, 1.02, 1.08, 1.25, 1.55]

base = 50000
tendencia = [base * (1 + 0.02 * i) for i in range(24)]

ventas = [int(tendencia[i] * estacionalidad[i] * (1 + random.uniform(-0.05, 0.05)))
          for i in range(24)]

gastos = [int(v * random.uniform(0.55, 0.70)) for v in ventas]
unidades = [int(v / random.uniform(280, 320)) for v in ventas]

datos = {
    "mes": meses,
    "ventas": ventas,
    "gastos": gastos,
    "unidades": unidades
}

df = pd.DataFrame(datos)
df.to_excel("data/ventas.xlsx", index=False)

print("Archivo creado:")
print(df.to_string(index=False))