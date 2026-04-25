import pandas as pd

datos = {
    "codigo": ["P001", "P002", "P003", "P004", "P005", "P006", "P007", "P008",
               "P009", "P010", "P011"],

    "producto": [
        "Tornillo 5mm",
        "Tuerca M8",
        "Bulón 10mm",
        "Arandela plana",
        "Tornillo autoperforante",
        "Remache 4mm",
        "Varilla roscada 1m",
        "Espárrago M12",
        "Perfil de aluminio 2m",   # proveedor, con precio
        "Chapa galvanizada 1mm",   # proveedor, con precio
        "Conector especial XR3",   # proveedor, SIN precio
    ],

    # Tipo: "propio" = stock propio | "proveedor" = viene de afuera
    "tipo": ["propio", "propio", "propio", "propio", "propio", "propio", "propio", "propio",
             "proveedor", "proveedor", "proveedor"],

    "proveedor": [None, None, None, None, None, None, None, None,
                  "MetalArg SA", "ChapasNor", "ImportTech"],

    "precio_unitario": [12.50, 8.00, 25.00, 5.50, 15.00, 9.00, 180.00, 45.00,
                        320.00, 870.00, None],  # None = precio desconocido

    "precio_compra": [None, None, None, None, None, None, None, None,
                      280.00, 750.00, None],  # costo del proveedor

    "stock": [5000, 3200, 1800, 8000, 4500, 6000, 300, 900,
              0, 0, 0],  # proveedores arrancan en 0

    "descuento_minorista": [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5],
    "descuento_mayorista": [15, 12, 18, 10, 15, 12, 20, 18, 10, 10, 10],
    "minimo_mayorista":    [100, 100, 50, 200, 100, 150, 10, 30, 5, 2, 1],
}

df = pd.DataFrame(datos)
df.to_excel("data/productos.xlsx", index=False)

print("Archivo creado:")
print(df.to_string(index=False))