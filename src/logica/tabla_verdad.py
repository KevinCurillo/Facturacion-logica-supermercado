"""Módulo generador automático de tablas de verdad para fórmulas proposicionales."""

from typing import Any
from .formulas import Formula


class TablaVerdad:
    """Construye y formatea las 2^n combinaciones de verdad de una Formula."""

    def __init__(self, formula: Formula, orden: list[str] | None = None) -> None:
        self.formula = formula
        variables_formula = formula.variables()

        if orden is None:
            self.lista_variables: list[str] = sorted(variables_formula)
        else:
            if set(orden) != variables_formula or len(orden) != len(variables_formula):
                raise ValueError(
                    "`orden` debe contener exactamente las variables de la fórmula sin duplicados."
                )
            self.lista_variables = list(orden)

    def _generar_valuaciones(self) -> list[dict[str, bool]]:
        """Genera las 2^n valuaciones posibles usando manipulación de bits."""
        n = len(self.lista_variables)
        if n == 0:
            return [{}]

        valuaciones: list[dict[str, bool]] = []
        total_filas = 2 ** n

        for i in range(total_filas):
            valuacion: dict[str, bool] = {}
            for j, var in enumerate(self.lista_variables):
                # Extrae el bit j-ésimo; 0 -> True (V) y 1 -> False (F)
                # para conservar el orden estándar V...V -> F...F
                bit = (i >> (n - 1 - j)) & 1
                valuacion[var] = (bit == 0)
            valuaciones.append(valuacion)

        return valuaciones

    def generar(self) -> list[dict[str, Any]]:
        """Retorna las 2^n filas con la valuación, resultado booleano y resultado en Z2."""
        filas: list[dict[str, Any]] = []
        for valuacion in self._generar_valuaciones():
            res_bool = self.formula.evaluar(valuacion)
            res_z2 = self.formula.evaluar_z2(valuacion)
            filas.append(
                {
                    "valuacion": valuacion,
                    "resultado": res_bool,
                    "resultado_z2": res_z2,
                }
            )
        return filas

    def coincide_con_z2(self) -> bool:
        """True si la evaluación clásica y la de Z2 coinciden en las 2^n filas."""
        return all(int(f["resultado"]) == f["resultado_z2"] for f in self.generar())

    def es_tautologia(self) -> bool:
        """Devuelve True si la fórmula es verdadera en las 2^n filas."""
        return all(fila["resultado"] for fila in self.generar())

    def es_contradiccion(self) -> bool:
        """Devuelve True si la fórmula es falsa en las 2^n filas."""
        return all(not fila["resultado"] for fila in self.generar())

    def formatear_tabla(self) -> str:
        """Genera una representación tabular en texto plano con V/F y Z2."""
        filas = self.generar()
        encabezados = self.lista_variables + [str(self.formula), "Z2"]
        linea_header = " | ".join(encabezados)
        separador = "-" * len(linea_header)
        lineas = [linea_header, separador]

        for fila in filas:
            vals = ["V" if fila["valuacion"][v] else "F" for v in self.lista_variables]
            res_vf = "V" if fila["resultado"] else "F"
            res_z2 = str(fila["resultado_z2"])
            lineas.append(" | ".join(vals + [res_vf, res_z2]))

        return "\n".join(lineas)
    