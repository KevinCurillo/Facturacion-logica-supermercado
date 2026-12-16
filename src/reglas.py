"""Reglas de facturación."""

from dataclasses import dataclass
from typing import Iterable

#from .formulas import And, Formula, Implica, Not, Var  -------> ERROR ANTIGUO (Jose)
from .logica.formulas import And, Formula, Implica, Not, Var


@dataclass(frozen=True)
class Regla:
    codigo: str
    nombre: str
    formula: Formula
    descripcion: str

    def verificar(self, valuacion: dict[str, bool]) -> bool:
        """Devuelve True si se cumple y False si se viola."""
        return self.formula.evaluar(valuacion)


R1 = Regla(
    "R1", "Identificación", Implica(Var("a"), Var("i")),
    "Si se cumple a, se requiere identificación (i).",
)
R2 = Regla(
    "R2", "Condición para D5", Implica(And(Var("f"), Not(Var("p"))), Var("D5")),
    "Si f es verdadera y p es falsa, debe cumplirse D5.",
)

#R3 = Regla(
    #"R3", "Requisito de D5", Implica(Var("D5"), Var("f")),
    #"Para aplicar D5 se requiere que f sea verdadera.",
#)
#R4 = Regla(
    #"R4", "Incompatibilidad", Implica(Var("p"), Not(Var("D5"))),
    #"Si se cumple p, no se puede aplicar D5.",
#)

##SOLUCION ERROR REGLAS 3 y 4##

R3 = Regla(
    "R3", "IVA tarifa cero",
    Implica(Var("t"), Var("z")),
    "Si el producto tiene tarifa cero, su IVA debe ser 0%.",
)

R4 = Regla(
    "R4", "Restricción de alcohol",
    Implica(Var("e"), Var("m")),
    "Si existe alcohol en el carrito, el cliente debe ser mayor de edad.",
)


class MotorReglas:
    def __init__(self, reglas_activas: Iterable[Regla] = (R1, R2, R3, R4)):
        self.reglas_activas = list(reglas_activas)

    def evaluar_todas(self, valuacion: dict[str, bool]) -> dict[str, list[str]]:
        """Agrupa los códigos de las reglas activas según su resultado."""
        resultado = {"cumplidas": [], "violadas": []}
        for regla in self.reglas_activas:
            grupo = "cumplidas" if regla.verificar(valuacion) else "violadas"
            resultado[grupo].append(regla.codigo)
        return resultado


if __name__ == "__main__":
    ejemplo = {"a": True, "i": False, "f": True, "p": False, "D5": True}
    print(MotorReglas().evaluar_todas(ejemplo))
