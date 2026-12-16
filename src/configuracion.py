"""
Lee los parámetros del negocio desde el archivo config/configuracion.json.

Si cambia el IVA, el límite de $50 o el descuento, solo se edita el JSON
y no hay que tocar el código.
"""
import json
import os

# Ruta del archivo JSON (carpeta config, al lado de la carpeta src)
CARPETA_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_JSON = os.path.join(CARPETA_PROYECTO, "config", "configuracion.json")


class Configuracion:
    """Guarda los parámetros del negocio leídos del JSON."""

    def __init__(self, ruta=RUTA_JSON):
        archivo = open(ruta, encoding="utf-8")
        datos = json.load(archivo)
        archivo.close()

        self.limite_identificacion = datos["limite_identificacion"]  # 50.00
        self.iva_general = datos["iva_general"]                      # 0.15
        self.descuento_fidelidad = datos["descuento_fidelidad"]      # 0.05
        self.reglas_activas = datos["reglas_activas"]                # ["R1", "R2", "R3", "R4"]
        self.catalogo = datos["catalogo"]                            # productos a la venta

    def regla_activa(self, codigo):
        """Devuelve True si la regla (por ejemplo "R1") está activada en el JSON."""
        return codigo in self.reglas_activas
