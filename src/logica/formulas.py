"""Módulo de fórmulas proposicionales y evaluación en lógica clásica y Z2."""

from abc import ABC, abstractmethod


class Formula(ABC):
    """Clase base abstracta para cualquier fórmula lógica del sistema."""

    @abstractmethod
    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        """Evalúa la fórmula en lógica clásica (True/False) dada una valuación."""

    @abstractmethod
    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        """Evalúa la fórmula mediante aritmética módulo 2 (0 o 1) en Z2."""

    @abstractmethod
    def variables(self) -> set[str]:
        """Retorna el conjunto de nombres de variables proposicionales de la fórmula."""

    @abstractmethod
    def __str__(self) -> str:
        """Representación simbólica legible de la fórmula."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self})"

    def es_equivalente_a(self, otra: "Formula") -> bool:
        """Verifica si esta fórmula es lógicamente equivalente a otra en todas las valuaciones."""
        vars_totales = sorted(self.variables() | otra.variables())
        n = len(vars_totales)
        for i in range(2 ** n):
            valuacion = {
                var: (((i >> (n - 1 - j)) & 1) == 0)
                for j, var in enumerate(vars_totales)
            }
            if self.evaluar(valuacion) != otra.evaluar(valuacion):
                return False
        return True

class Var(Formula):
    """Representa una variable proposicional atómica (ej. 'a', 'i', 'f', 'D5')."""

    def __init__(self, nombre: str) -> None:
        if not nombre or not isinstance(nombre, str):
            raise ValueError("El nombre de la variable debe ser una cadena no vacía.")
        self.nombre = nombre

    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        if self.nombre not in valuacion:
            raise KeyError(f"La variable '{self.nombre}' no está definida en la valuación.")
        return bool(valuacion[self.nombre])

    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        if self.nombre not in valuacion:
            raise KeyError(f"La variable '{self.nombre}' no está definida en la valuación.")
        return int(bool(valuacion[self.nombre]))

    def variables(self) -> set[str]:
        return {self.nombre}

    def __str__(self) -> str:
        return self.nombre


class Not(Formula):
    """Conectivo unario de negación (¬p)."""

    def __init__(self, operando: Formula) -> None:
        self.operando = operando

    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        return not self.operando.evaluar(valuacion)

    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        # En Z2: ¬p = 1 ⊕ p
        p = self.operando.evaluar_z2(valuacion)
        return (1 + p) % 2

    def variables(self) -> set[str]:
        return self.operando.variables()

    def __str__(self) -> str:
        if isinstance(self.operando, Var):
            return f"¬{self.operando}"
        return f"¬({self.operando})"


class And(Formula):
    """Conectivo binario de conjunción (p ∧ q)."""

    def __init__(self, izquierda: Formula, derecha: Formula) -> None:
        self.izquierda = izquierda
        self.derecha = derecha

    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        return self.izquierda.evaluar(valuacion) and self.derecha.evaluar(valuacion)

    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        # En Z2: p ∧ q = p · q
        p = self.izquierda.evaluar_z2(valuacion)
        q = self.derecha.evaluar_z2(valuacion)
        return (p * q) % 2

    def variables(self) -> set[str]:
        return self.izquierda.variables() | self.derecha.variables()

    def __str__(self) -> str:
        return f"({self.izquierda} ∧ {self.derecha})"


class Or(Formula):
    """Conectivo binario de disyunción inclusiva (p ∨ q)."""

    def __init__(self, izquierda: Formula, derecha: Formula) -> None:
        self.izquierda = izquierda
        self.derecha = derecha

    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        return self.izquierda.evaluar(valuacion) or self.derecha.evaluar(valuacion)

    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        # En Z2: p ∨ q = p ⊕ q ⊕ (p · q)
        p = self.izquierda.evaluar_z2(valuacion)
        q = self.derecha.evaluar_z2(valuacion)
        return (p + q + (p * q)) % 2

    def variables(self) -> set[str]:
        return self.izquierda.variables() | self.derecha.variables()

    def __str__(self) -> str:
        return f"({self.izquierda} ∨ {self.derecha})"


class Implica(Formula):
    """Conectivo binario de implicación o condicional (p → q)."""

    def __init__(self, antecedente: Formula, consecuente: Formula) -> None:
        self.antecedente = antecedente
        self.consecuente = consecuente

    def evaluar(self, valuacion: dict[str, bool]) -> bool:
        # p → q equivale a ¬p ∨ q
        return (not self.antecedente.evaluar(valuacion)) or self.consecuente.evaluar(valuacion)

    def evaluar_z2(self, valuacion: dict[str, bool | int]) -> int:
        # En Z2: p → q = 1 ⊕ p ⊕ (p · q)
        p = self.antecedente.evaluar_z2(valuacion)
        q = self.consecuente.evaluar_z2(valuacion)
        return (1 + p + (p * q)) % 2

    def variables(self) -> set[str]:
        return self.antecedente.variables() | self.consecuente.variables()

    def __str__(self) -> str:
        return f"({self.antecedente} → {self.consecuente})"
    