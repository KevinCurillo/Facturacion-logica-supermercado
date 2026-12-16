"""
Interfaz de demostración en Streamlit.

Para abrirla, desde la carpeta del proyecto:
    streamlit run app.py
"""
import streamlit as st

from src.configuracion import Configuracion
from src.modelos import Producto, Cliente, Carrito
from src.facturacion import Factura
from src.reglas import R1, R2, R3, R4
from src.logica.tabla_verdad import TablaVerdad


def texto_vf(valor):
    """Convierte True/False en "V"/"F"."""
    if valor:
        return "V"
    return "F"


def dinero(valor):
    """Da formato de dinero: 5.3 -> "$5.30"."""
    return "$" + format(valor, ".2f")


st.set_page_config(page_title="Facturación con lógica proposicional", layout="wide")
config = Configuracion()

st.title("Motor de reglas de facturación")
st.caption("Supermercado · Lógica proposicional, predicados y tablas de verdad")

# ======================================================================
# 1. Datos del cliente (barra lateral)
# ======================================================================
st.sidebar.header("Cliente")
nombre = st.sidebar.text_input("Nombre", "Consumidor final")
identificacion = st.sidebar.text_input("Cédula / RUC / Pasaporte", "",
                                       help="Déjalo vacío si es consumidor final")
edad = st.sidebar.number_input("Edad", min_value=0, max_value=120, value=25)
tarjeta = st.sidebar.checkbox("Tiene tarjeta de fidelidad")

cliente = Cliente(nombre=nombre, identificacion=identificacion,
                  edad=int(edad), tiene_tarjeta=tarjeta)

# ======================================================================
# 2. Carrito: una casilla de cantidad por cada producto del catálogo
# ======================================================================
st.header("Carrito")
carrito = Carrito()

for item in config.catalogo:
    texto = item["nombre"] + " — " + dinero(item["precio"])
    if item["tarifa0"]:
        texto = texto + "  · IVA 0 %"
    if item["promo"]:
        texto = texto + "  · promoción"
    if item["alcohol"]:
        texto = texto + "  · alcohol"

    cantidad = st.number_input(texto, min_value=0, max_value=50, value=0, key=item["nombre"])

    if cantidad > 0:
        producto = Producto(nombre=item["nombre"], precio=item["precio"],
                            cantidad=int(cantidad), tarifa0=item["tarifa0"],
                            promo=item["promo"], alcohol=item["alcohol"])
        carrito.agregar(producto)

factura = Factura(cliente, carrito, config)

# ======================================================================
# 3. Resultados en tres pestañas
# ======================================================================
pestana_factura, pestana_reglas, pestana_tablas = st.tabs(
    ["Factura", "Reporte de reglas", "Tablas de verdad"])

# ---------------------------- Factura ---------------------------------
with pestana_factura:
    if carrito.esta_vacio():
        st.info("Agrega productos al carrito para generar la factura.")
    else:
        if factura.es_valida():
            st.success("Venta válida: se cumplen todas las reglas.")
        else:
            st.error("Venta rechazada")
            for motivo in factura.motivos_rechazo():
                st.write("- " + motivo)

        if identificacion == "":
            st.write("**Cliente:** " + nombre + " · **Identificación:** Consumidor final")
        else:
            st.write("**Cliente:** " + nombre + " · **Identificación:** " + identificacion)

        detalle = []
        for linea in factura.lineas:
            detalle.append({
                "Producto": linea.producto.nombre,
                "Cant.": linea.producto.cantidad,
                "Subtotal": dinero(linea.subtotal),
                "Descuento": dinero(linea.descuento),
                "IVA": str(int(linea.tasa_iva * 100)) + " %",
                "Valor IVA": dinero(linea.iva),
                "Total": dinero(linea.total),
            })
        st.dataframe(detalle, hide_index=True)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Subtotal", dinero(factura.subtotal()))
        col2.metric("Descuento", dinero(factura.descuento()))
        col3.metric("IVA", dinero(factura.iva()))
        col4.metric("Total a pagar", dinero(factura.total()))

        if factura.todo_tarifa_cero():
            st.caption("∀x ∈ C Tarifa0(x) es verdadero: ningún producto de esta compra paga IVA.")

# ------------------------- Reporte de reglas --------------------------
with pestana_reglas:
    if carrito.esta_vacio():
        st.info("Agrega productos al carrito para ver el reporte de reglas.")
    else:
        texto = "Valores de verdad de esta compra: "
        for variable in factura.valuacion:
            texto = texto + "**" + variable + "** = " + texto_vf(factura.valuacion[variable]) + "   "
        st.write(texto)
        st.dataframe(factura.reporte(), hide_index=True)

# -------------------------- Tablas de verdad --------------------------
with pestana_tablas:
    reglas = {"R1": R1, "R2": R2, "R3": R3, "R4": R4}
    codigo = st.selectbox("Regla", ["R1", "R2", "R3", "R4"])
    regla = reglas[codigo]
    st.write("**" + regla.codigo + " — " + regla.nombre + "**: " + str(regla.formula))

    # Orden de las columnas igual al del informe (por ejemplo, R2: f, p, D5)
    orden_variables = {
        "R1": ["a", "i"],
        "R2": ["f", "p", "D5"],
        "R3": ["t", "z"],
        "R4": ["e", "m"],
    }
    tabla_verdad = TablaVerdad(regla.formula, orden_variables[codigo])
    filas = tabla_verdad.generar()

    tabla = []
    for fila in filas:
        valuacion = fila["valuacion"]
        nueva = {}
        for variable in valuacion:
            nueva[variable] = texto_vf(valuacion[variable])
        nueva[str(regla.formula)] = texto_vf(fila["resultado"])
        nueva["En ℤ₂"] = fila["resultado_z2"]

        # Se marca la fila que corresponde a la compra actual (R1 y R4)
        es_la_compra = not carrito.esta_vacio()
        for variable in valuacion:
            if factura.valuacion.get(variable) != valuacion[variable]:
                es_la_compra = False
        if es_la_compra:
            nueva["Compra actual"] = "◀"
        else:
            nueva["Compra actual"] = ""

        tabla.append(nueva)

    n = len(regla.formula.variables())
    st.caption(str(len(filas)) + " combinaciones (2^" + str(n) + ")")
    st.dataframe(tabla, hide_index=True)

    if tabla_verdad.coincide_con_z2():
        st.success("La evaluación clásica y la del anillo booleano ℤ₂ coinciden en todas las filas.")
    else:
        st.error("La evaluación clásica y la de ℤ₂ NO coinciden.")
