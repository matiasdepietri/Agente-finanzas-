import pandas as pd
from pathlib import Path
from datetime import datetime
from tools.presupuesto import _normalizar

ARCHIVO_PEDIDOS = Path("data/pedidos.xlsx")
ARCHIVO_PRODUCTOS = Path("data/productos.xlsx")


def _cargar_productos():
    try:
        return pd.read_excel(ARCHIVO_PRODUCTOS)
    except Exception:
        return None


def _cargar_pedidos():
    if not ARCHIVO_PEDIDOS.exists():
        return pd.DataFrame(columns=[
            "numero_pedido", "fecha", "tipo_documento", "estado",
            "cliente", "codigo_producto", "producto", "tipo_producto",
            "proveedor", "cantidad", "precio_unitario", "precio_compra",
            "subtotal", "precio_a_confirmar", "notas"
        ])
    try:
        return pd.read_excel(ARCHIVO_PEDIDOS)
    except Exception:
        return pd.DataFrame(columns=[
            "numero_pedido", "fecha", "tipo_documento", "estado",
            "cliente", "codigo_producto", "producto", "tipo_producto",
            "proveedor", "cantidad", "precio_unitario", "precio_compra",
            "subtotal", "precio_a_confirmar", "notas"
        ])


def _generar_numero_pedido(df_pedidos):
    if df_pedidos.empty:
        return "PED-0001"
    ultimos = df_pedidos["numero_pedido"].dropna()
    if ultimos.empty:
        return "PED-0001"
    ultimo = ultimos.iloc[-1]
    try:
        numero = int(ultimo.split("-")[1]) + 1
        return f"PED-{numero:04d}"
    except Exception:
        return "PED-0001"


def registrar_pedido(cliente: str, items: list[dict], tipo_documento: str = "cotizacion") -> str:
    productos_df = _cargar_productos()
    if productos_df is None:
        return "Error: no se pudo cargar el catalogo de productos. Verifica que exista data/productos.xlsx."

    pedidos_df = _cargar_pedidos()
    numero = _generar_numero_pedido(pedidos_df)
    fecha = datetime.now().strftime("%Y-%m-%d")

    filas_nuevas = []
    resumen_lineas = []
    total_general = 0
    hay_precios_pendientes = False

    for item in items:
        codigo = item.get("codigo", "").strip().upper()
        cantidad = item.get("cantidad", 0)

        termino = _normalizar(codigo)
        codigos_norm = productos_df["codigo"].apply(_normalizar)
        nombres_norm = productos_df["producto"].apply(_normalizar)
        match = productos_df[
            codigos_norm.str.contains(termino, na=False) |
            nombres_norm.str.contains(termino, na=False)
        ]

        if match.empty:
            resumen_lineas.append(f"  Producto '{codigo}' no encontrado en el catalogo.")
            continue

        prod = match.iloc[0]
        nombre = prod["producto"]
        tipo_prod = prod.get("tipo", "propio")
        proveedor = prod.get("proveedor", None)
        precio = prod.get("precio_unitario", None)
        precio_compra = prod.get("precio_compra", None)
        stock = prod.get("stock", 0)

        precio_a_confirmar = False
        notas = ""

        if pd.isna(precio) or precio is None:
            precio_a_confirmar = True
            hay_precios_pendientes = True
            subtotal = 0
            notas = f"Precio pendiente de confirmar con proveedor {proveedor}"
            resumen_lineas.append(
                f"  {nombre} x{cantidad} - PRECIO A CONFIRMAR (proveedor: {proveedor})"
            )
        else:
            subtotal = round(precio * cantidad, 2)
            total_general += subtotal

            if tipo_prod == "propio" and stock < cantidad:
                notas = f"Stock insuficiente: disponible {stock}, pedido {cantidad}"
                resumen_lineas.append(
                    f"  {nombre} x{cantidad} = ${subtotal:,.2f} - STOCK INSUFICIENTE (hay {stock})"
                )
            elif tipo_prod == "proveedor":
                notas = "Producto de proveedor - se debe generar orden de compra"
                resumen_lineas.append(
                    f"  {nombre} x{cantidad} = ${subtotal:,.2f} - requiere compra a {proveedor}"
                )
            else:
                resumen_lineas.append(
                    f"  {nombre} x{cantidad} = ${subtotal:,.2f}"
                )

        filas_nuevas.append({
            "numero_pedido": numero,
            "fecha": fecha,
            "tipo_documento": tipo_documento,
            "estado": "borrador",
            "cliente": cliente,
            "codigo_producto": codigo,
            "producto": nombre,
            "tipo_producto": tipo_prod,
            "proveedor": proveedor if not pd.isna(proveedor) else "",
            "cantidad": cantidad,
            "precio_unitario": precio if not pd.isna(precio) else None,
            "precio_compra": precio_compra if not pd.isna(precio_compra) else None,
            "subtotal": subtotal if not precio_a_confirmar else 0,
            "precio_a_confirmar": precio_a_confirmar,
            "notas": notas,
        })

    if not filas_nuevas:
        return "No se pudo registrar ningun item. Verifica los codigos de producto."

    nuevos_df = pd.DataFrame(filas_nuevas)
    pedidos_actualizado = pd.concat([pedidos_df, nuevos_df], ignore_index=True)

    try:
        pedidos_actualizado.to_excel(ARCHIVO_PEDIDOS, index=False)
    except Exception as e:
        return f"Error al guardar el pedido: {e}. Los datos no se perdieron, intenta de nuevo."

    aviso_pendiente = (
        "\nHay productos sin precio. Se debera cotizar con el proveedor antes de confirmar."
        if hay_precios_pendientes else ""
    )

    return (
        f"{tipo_documento.upper()} #{numero} registrado para {cliente}\n"
        f"Fecha: {fecha}\n\n"
        f"Items:\n" + "\n".join(resumen_lineas) +
        f"\n\nTotal confirmado: ${total_general:,.2f}{aviso_pendiente}\n"
        f"Estado: BORRADOR - guardado en data/pedidos.xlsx"
    )


def listar_pedidos(cliente: str = None, estado: str = None) -> str:
    df = _cargar_pedidos()

    if df.empty:
        return "No hay pedidos registrados todavia."

    if cliente:
        df = df[df["cliente"].str.lower().str.contains(cliente.lower(), na=False)]
    if estado:
        df = df[df["estado"].str.lower() == estado.lower()]

    if df.empty:
        return "No se encontraron pedidos con esos filtros."

    resumen = []
    for numero, grupo in df.groupby("numero_pedido"):
        fila = grupo.iloc[0]
        total = grupo["subtotal"].sum()
        pendientes = grupo["precio_a_confirmar"].sum()
        resumen.append(
            f"#{numero} | {fila['tipo_documento']} | {fila['cliente']} | "
            f"{fila['fecha']} | Estado: {fila['estado']} | "
            f"Total: ${total:,.2f}" +
            (f" + {int(pendientes)} item(s) sin precio" if pendientes > 0 else "")
        )

    return "Pedidos registrados:\n" + "\n".join(resumen)

def consultar_pedido(numero: str) -> str:
    df = _cargar_pedidos()

    if df.empty:
        return "No hay pedidos registrados todavia."

    numero_norm = numero.strip().upper()
    match = df[df["numero_pedido"].str.upper().str.contains(numero_norm, na=False)]

    if match.empty:
        return f"No se encontro el pedido '{numero}'."

    numeros_unicos = match["numero_pedido"].unique()
    if len(numeros_unicos) > 1:
        return f"Se encontraron multiples pedidos: {', '.join(numeros_unicos)}. Especifica mejor."

    fila0 = match.iloc[0]
    total_confirmado = match.loc[match["precio_a_confirmar"] == False, "subtotal"].sum()
    items_pendientes = int(match["precio_a_confirmar"].sum())
    cantidad_items = len(match)

    texto = f"PEDIDO {fila0['numero_pedido']}\n"
    texto += "=" * 50 + "\n"
    texto += f"Cliente: {fila0['cliente']}\n"
    texto += f"Fecha: {fila0['fecha']}\n"
    texto += f"Tipo de documento: {fila0['tipo_documento']}\n"
    texto += f"Estado: {fila0['estado']}\n"
    texto += f"Cantidad de items: {cantidad_items}\n\n"

    texto += "ITEMS DEL PEDIDO:\n"
    texto += "-" * 50 + "\n"

    for num_item, (_, item) in enumerate(match.iterrows(), start=1):
        texto += f"\nItem #{num_item}\n"
        texto += f"  Codigo: {item['codigo_producto']}\n"
        texto += f"  Producto: {item['producto']}\n"
        texto += f"  Tipo: {item['tipo_producto']}\n"

        proveedor = item.get('proveedor', '')
        if pd.notna(proveedor) and str(proveedor).strip():
            texto += f"  Proveedor: {proveedor}\n"

        texto += f"  Cantidad: {item['cantidad']}\n"

        if item["precio_a_confirmar"]:
            texto += f"  Precio unitario: A CONFIRMAR\n"
            texto += f"  Subtotal: A CONFIRMAR\n"
        else:
            texto += f"  Precio unitario: ${item['precio_unitario']:,.2f}\n"
            texto += f"  Subtotal: ${item['subtotal']:,.2f}\n"

        nota = item.get('notas', '')
        if pd.notna(nota) and str(nota).strip():
            texto += f"  Nota: {nota}\n"

    texto += "\n" + "=" * 50 + "\n"
    texto += f"Total confirmado: ${total_confirmado:,.2f}\n"
    if items_pendientes > 0:
        texto += f"Items con precio a confirmar: {items_pendientes}\n"

    return texto

def confirmar_pedido(numero: str) -> str:
    df = _cargar_pedidos()

    if df.empty:
        return "No hay pedidos registrados todavia."

    numero_norm = numero.strip().upper()
    mask = df["numero_pedido"].astype(str).str.upper() == numero_norm

    if not mask.any():
        return f"No se encontro el pedido '{numero}'."

    estado_actual = df.loc[mask, "estado"].iloc[0]

    if estado_actual == "confirmado":
        return f"El pedido {numero_norm} ya estaba confirmado."
    if estado_actual == "cancelado":
        return f"El pedido {numero_norm} esta cancelado y no se puede confirmar. Crea uno nuevo."

    df.loc[mask, "estado"] = "confirmado"

    try:
        df.to_excel(ARCHIVO_PEDIDOS, index=False)
    except Exception as e:
        return f"Error al guardar: {e}"

    return f"Pedido {numero_norm} CONFIRMADO. Paso de borrador a confirmado."


def cancelar_pedido(numero: str) -> str:
    df = _cargar_pedidos()

    if df.empty:
        return "No hay pedidos registrados todavia."

    numero_norm = numero.strip().upper()
    mask = df["numero_pedido"].astype(str).str.upper() == numero_norm

    if not mask.any():
        return f"No se encontro el pedido '{numero}'."

    estado_actual = df.loc[mask, "estado"].iloc[0]

    if estado_actual == "cancelado":
        return f"El pedido {numero_norm} ya estaba cancelado."

    df.loc[mask, "estado"] = "cancelado"

    try:
        df.to_excel(ARCHIVO_PEDIDOS, index=False)
    except Exception as e:
        return f"Error al guardar: {e}"

    return f"Pedido {numero_norm} CANCELADO."