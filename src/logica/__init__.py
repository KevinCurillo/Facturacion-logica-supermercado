"""Paquete del núcleo lógico basado en lógica proposicional, predicados y Z2."""

from .formulas import Formula, Var, Not, And, Or, Implica
from .cuantificadores import Predicado, ParaTodo, Existe
from .tabla_verdad import TablaVerdad

__all__ = [
    "Formula",
    "Var",
    "Not",
    "And",
    "Or",
    "Implica",
    "Predicado",
    "ParaTodo",
    "Existe",
    "TablaVerdad",
]