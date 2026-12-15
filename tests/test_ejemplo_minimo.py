
from src.logica.formulas import Var, Not, And, Implica
from src.logica.tabla_verdad import TablaVerdad


class TestFormulas:

    def test_tabla_r2(self):
        formula = Implica(
            And(Var("f"), Not(Var("p"))),
            Var("D5")
        )

        tabla = TablaVerdad(formula, orden=["f", "p", "D5"])
        filas = tabla.generar()

        esperados = [
            True, True, True, False,
            True, True, True, True
        ]

        assert len(filas) == 8

        obtenidos = [fila["resultado"] for fila in filas]

        assert obtenidos == esperados
