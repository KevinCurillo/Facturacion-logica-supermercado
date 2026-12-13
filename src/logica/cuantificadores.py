"""Módulo de predicados y cuantificadores sobre el dominio finito del carrito."""

from typing import Any, Callable, Sequence
from .formulas import Formula


class Predicado:
    """Representa un predicado P(x) evaluable sobre cada producto del carrito."""

    def __init__(self, nombre: str, funcion: Callable[[Any], bool]) -> None:
        if not nombre or not isinstance(nombre, str):
            raise ValueError("El nombre del predicado debe ser una cadena no vacía.")
        if not callable(funcion):
            raise TypeError("El segundo argumento debe ser una función evaluable.")
        self.nombre = nombre
        self.funcion = funcion

    def evaluar(self, producto: Any) -> bool:
        """Evalúa P(x) para un producto concreto y devuelve True o False."""
        return bool(self.funcion(producto))

    def __str__(self) -> str:
        return f"{self.nombre}(x)"


class ParaTodo(Formula):
    """Cuantificador universal ∀x ∈ C P(x). Con carrito vacío retorna True."""

    def __init__(self, carrito: Sequence[Any], predicado: Predicado) -> None:
        self.carrito = list(carrito)
        self.predicado = predicado

    def evaluar(self, valuacion: dict[str, bool] | None = None) -> bool:
        # Si el carrito está vacío, ∀x ∈ ∅ P(x) es verdadero por vacuidad
        for producto in self.carrito:
            if not self.predicado.evaluar(producto):
                return False
        return True

    def evaluar_z2(self, valuacion: dict[str, bool | int] | None = None) -> int:
        # Producto en Z2 de todas las evaluaciones (elemento neutro = 1)
        resultado = 1
        for producto in self.carrito:
            valor = int(self.predicado.evaluar(producto))
            resultado = (resultado * valor) % 2
        return resultado

    def variables(self) -> set[str]:
        return set()

    def __str__(self) -> str:
        return f"∀x ∈ C ({self.predicado})"


class Existe(Formula):
    """Cuantificador existencial ∃x ∈ C P(x). Con carrito vacío retorna False."""

    def __init__(self, carrito: Sequence[Any], predicado: Predicado) -> None:
        self.carrito = list(carrito)
        self.predicado = predicado

    def evaluar(self, valuacion: dict[str, bool] | None = None) -> bool:
        # Si el carrito está vacío, ∃x ∈ ∅ P(x) es falso
        for producto in self.carrito:
            if self.predicado.evaluar(producto):
                return True
        return False

    def evaluar_z2(self, valuacion: dict[str, bool | int] | None = None) -> int:
        # Por De Morgan en Z2: ∃x P(x) = 1 ⊕ ∏(1 ⊕ P(x))
        prod_negados = 1
        for producto in self.carrito:
            valor = int(self.predicado.evaluar(producto))
            prod_negados = (prod_negados * ((1 + valor) % 2)) % 2
        return (1 + prod_negados) % 2

    def variables(self) -> set[str]:
        return set()

    def __str__(self) -> str:
        return f"∃x ∈ C ({self.predicado})"
    