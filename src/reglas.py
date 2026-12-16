"""Reglas de negocio del supermercado (R1 a R4) escritas como fórmulas lógicas."""

from dataclasses import dataclass
from typing import Iterable

from src.logica.formulas import And, Formula, Implica, Not, Var


@dataclass(frozen=True)
class Regla:
    """Una regla de negocio: su código, su nombre y su fórmula proposicional."""

    codigo: str
    nombre: str
    formula: Formula
    descripcion: str = ""

    def verificar(self, valuacion: dict[str, bool]) -> bool:
        """Devuelve True si se cumple y False si se viola."""
        return self.formula.evaluar(valuacion)


# R1: a → i
R1 = Regla(
    "R1", "Identificación", Implica(Var("a"), Var("i")),
    "Si el total supera $50 (a), el cliente debe identificarse (i).",
)

# R2: (f ∧ ¬p) → D5, evaluada para cada producto del carrito
R2 = Regla(
    "R2", "Descuento por tarjeta", Implica(And(Var("f"), Not(Var("p"))), Var("D5")),
    "Si el cliente tiene tarjeta (f) y el producto no está en promoción (p), "
    "se aplica el descuento del 5 % (D5).",
)

# R3: t → z, evaluada para cada producto del carrito
R3 = Regla(
    "R3", "IVA tarifa cero", Implica(Var("t"), Var("z")),
    "Si el producto tiene tarifa 0 (t), su IVA debe ser 0 % (z).",
)

# R4: e → m
R4 = Regla(
    "R4", "Restricción de alcohol", Implica(Var("e"), Var("m")),
    "Si existe alcohol en el carrito (e), el cliente debe ser mayor de edad (m).",
)


class MotorReglas:
    """Evalúa un grupo de reglas activas sobre una misma valuación."""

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
    ejemplo = {"a": True, "i": False, "f": True, "p": False, "D5": True,
               "t": True, "z": True, "e": True, "m": False}
    print(MotorReglas().evaluar_todas(ejemplo))
