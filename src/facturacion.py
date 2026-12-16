"""
Módulo de facturación.

Arma la factura de una compra usando las reglas de src/reglas.py:
  R1: a → i                          (compra mayor a $50 exige identificación)
  R2: ∀x ((f ∧ ¬Promo(x)) → D5(x))   (descuento del 5 % por tarjeta)
  R3: ∀x (Tarifa0(x) → IVA0(x))      (productos con IVA 0 %)
  R4: (∃x Alcohol(x)) → MayorEdad(c) (alcohol solo a mayores de edad)

No usa Streamlit, así que se puede probar sin la interfaz.
"""
from src.configuracion import Configuracion
from src.logica.cuantificadores import Predicado, ParaTodo, Existe
from src.reglas import R1, R2, R3, R4, MotorReglas


# Funciones que usan los predicados Alcohol(x) y Tarifa0(x)
def es_alcohol(producto):
    return producto.alcohol


def es_tarifa_cero(producto):
    return producto.tarifa0


def regla_exige(regla, valuacion, variable):
    """
    Devuelve True si la regla obliga a que 'variable' sea verdadera.

    Se prueba la regla poniendo esa variable en Falso:
    si la regla se viola, quiere decir que la regla exige que sea Verdadero.

    Ejemplo con R2 = (f ∧ ¬p) → d:
      cliente con tarjeta (f = V) y producto sin promoción (p = F).
      Con d = F la regla da F (se viola), entonces el descuento es obligatorio.
    """
    prueba = dict(valuacion)   # copia para no cambiar la original
    prueba[variable] = False
    return not regla.verificar(prueba)


class LineaFactura:
    """Un producto de la factura con su descuento e IVA calculados."""

    def __init__(self, producto, porcentaje_descuento, tasa_iva):
        self.producto = producto
        self.tasa_iva = tasa_iva
        self.subtotal = round(producto.precio * producto.cantidad, 2)
        self.descuento = round(self.subtotal * porcentaje_descuento, 2)
        base = self.subtotal - self.descuento
        self.iva = round(base * tasa_iva, 2)
        self.total = round(base + self.iva, 2)


class Factura:
    """Factura de una compra: calcula los valores y verifica las reglas."""

    def __init__(self, cliente, carrito, config=None):
        if config is None:
            config = Configuracion()
        self.cliente = cliente
        self.carrito = carrito
        self.config = config
        self.lineas = []        # una LineaFactura por producto
        self.valuacion = {}     # valores V/F de las variables a, i, f, e, m
        self.resultados = {}    # "R1": True (se cumple) o False (se viola)
        self.calcular()

    # ------------------------------------------------------------------
    # Cálculo
    # ------------------------------------------------------------------
    def calcular(self):
        """Paso 1: calcula cada producto. Paso 2: verifica R1 y R4."""
        self.lineas = []
        for producto in self.carrito.productos:
            linea = self.calcular_linea(producto)
            self.lineas.append(linea)

        self.valuacion = self.construir_valuacion()

        reglas_compra = []
        if self.config.regla_activa("R1"):
            reglas_compra.append(R1)
        if self.config.regla_activa("R4"):
            reglas_compra.append(R4)

        motor = MotorReglas(reglas_compra)
        #self.resultados = motor.evaluar_todas(self.valuacion) ---> ERROR ANTIGUO
        grupos = motor.evaluar_todas(self.valuacion)
        self.resultados = {codigo: True for codigo in grupos["cumplidas"]}
        self.resultados.update({codigo: False for codigo in grupos["violadas"]})

    def calcular_linea(self, producto):
        """Aplica R2 (descuento) y R3 (IVA) a un producto del carrito."""
        # R2: (f ∧ ¬p) → d
        descuento = 0.0
        if self.config.regla_activa("R2"):
            valuacion_r2 = {"f": self.cliente.tiene_tarjeta, "p": producto.promo}
            #if regla_exige(R2, valuacion_r2, "d"): ----> ERROR ANTIGUO
            if regla_exige(R2, valuacion_r2, "D5"):
                descuento = self.config.descuento_fidelidad

        # R3: t → z
        tasa_iva = self.config.iva_general
        if self.config.regla_activa("R3"):
            valuacion_r3 = {"t": producto.tarifa0}
            if regla_exige(R3, valuacion_r3, "z"):
                tasa_iva = 0.0

        return LineaFactura(producto, descuento, tasa_iva)

    def construir_valuacion(self):
        """Asigna V o F a las variables que usan R1 y R4."""
        hay_alcohol = Existe(self.carrito.productos, Predicado("Alcohol", es_alcohol))

        valuacion = {}
        valuacion["a"] = self.total() > self.config.limite_identificacion
        valuacion["i"] = self.cliente.identificacion.strip() != ""
        valuacion["f"] = self.cliente.tiene_tarjeta
        valuacion["e"] = hay_alcohol.evaluar({})
        valuacion["m"] = self.cliente.es_mayor_de_edad()
        return valuacion

    # ------------------------------------------------------------------
    # Totales
    # ------------------------------------------------------------------
    def subtotal(self):
        suma = 0
        for linea in self.lineas:
            suma = suma + linea.subtotal
        return round(suma, 2)

    def descuento(self):
        suma = 0
        for linea in self.lineas:
            suma = suma + linea.descuento
        return round(suma, 2)

    def iva(self):
        suma = 0
        for linea in self.lineas:
            suma = suma + linea.iva
        return round(suma, 2)

    def total(self):
        suma = 0
        for linea in self.lineas:
            suma = suma + linea.total
        return round(suma, 2)

    # ------------------------------------------------------------------
    # Resultado y reporte
    # ------------------------------------------------------------------
    def es_valida(self):
        """La venta es válida si ninguna regla de la compra se viola."""
        for codigo in self.resultados:
            if self.resultados[codigo] == False:
                return False
        return True

    def motivos_rechazo(self):
        """Lista de mensajes con las reglas que se violaron."""
        motivos = []
        if self.resultados.get("R1") == False:
            motivos.append("La compra supera el límite y el cliente no se identificó (no puede ser consumidor final).")
        if self.resultados.get("R4") == False:
            motivos.append("El carrito tiene bebidas alcohólicas y el cliente es menor de edad.")
        return motivos

    def todo_tarifa_cero(self):
        """∀x ∈ C Tarifa0(x): True si ningún producto paga IVA."""
        para_todo = ParaTodo(self.carrito.productos, Predicado("Tarifa0", es_tarifa_cero))
        return para_todo.evaluar({})

    def reporte(self):
        """Lista con lo que pasó con cada regla (reporte interno)."""
        filas = []

        for regla in [R1, R4]:
            if self.config.regla_activa(regla.codigo):
                detalle = ""
                for variable in sorted(regla.formula.variables()):
                    valor = "V" if self.valuacion[variable] else "F"
                    detalle = detalle + variable + " = " + valor + "  "
                filas.append(self.fila_reporte(regla, detalle, self.resultados[regla.codigo]))

        # R2 y R3 se cumplen siempre: la factura aplica justo lo que exigen
        if self.config.regla_activa("R2"):
            nombres = []
            for linea in self.lineas:
                if linea.descuento > 0:
                    nombres.append(linea.producto.nombre)
            filas.append(self.fila_reporte(R2, "Descuento en: " + self.unir(nombres), True))

        if self.config.regla_activa("R3"):
            nombres = []
            for linea in self.lineas:
                if linea.tasa_iva == 0:
                    nombres.append(linea.producto.nombre)
            filas.append(self.fila_reporte(R3, "IVA 0 % en: " + self.unir(nombres), True))

        return filas

    def fila_reporte(self, regla, detalle, cumple):
        estado = "Se cumple" if cumple else "VIOLADA"
        return {
            "Regla": regla.codigo,
            "Nombre": regla.nombre,
            "Fórmula": str(regla.formula),
            "Detalle": detalle,
            "Estado": estado,
        }

    def unir(self, nombres):
        if len(nombres) == 0:
            return "ningún producto"
        return ", ".join(nombres)
