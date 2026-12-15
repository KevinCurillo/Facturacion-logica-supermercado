# Núcleo Lógico Discreto (`src/logica`)

Módulo implementado desde cero en Python mediante Programación Orientada a Objetos para la evaluación de reglas de negocio en lógica proposicional, predicados sobre dominio finito y aritmética modular en el anillo booleano $\mathbb{Z}_2$.

## Componentes principales
- **`formulas.py`**: Clase base `Formula` y conectivos (`Var`, `Not`, `And`, `Or`, `Implica`) con soporte para `evaluar()`, `evaluar_z2()` y `es_equivalente_a()`.
- **`cuantificadores.py`**: Clases `Predicado`, `ParaTodo` ($\forall$) y `Existe` ($\exists$) sobre la lista finita de productos del carrito.
- **`tabla_verdad.py`**: Clase `TablaVerdad` para generar las $2^n$ combinaciones con orden personalizado de variables y verificación clásico vs. $\mathbb{Z}_2$.

## Ejemplo rápido de uso
```python
from src.logica import Var, Not, And, Implica, TablaVerdad

r2 = Implica(And(Var("f"), Not(Var("p"))), Var("D5"))
tabla = TablaVerdad(r2, orden=["f", "p", "D5"])
print(tabla.formatear_tabla())