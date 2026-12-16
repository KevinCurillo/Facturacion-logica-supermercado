
from itertools import product
from src.reglas import R1, R2, R3, R4, MotorReglas


class TestReglas:

    def test_regla_r1(self):
        esperados = [True, False, True, True]

        for (a, i), esperado in zip(
            product([True, False], repeat=2), esperados
        ):
            assert R1.verificar({"a": a, "i": i}) == esperado

    def test_regla_r2(self):
        esperados = [
            True, True, True, False,
            True, True, True, True
        ]

        for (f, p, d5), esperado in zip(
            product([True, False], repeat=3), esperados
        ):
            assert R2.verificar({
                "f": f, "p": p, "D5": d5
            }) == esperado

    def test_regla_r3(self):
        esperados = [True, False, True, True]

        for (t, z), esperado in zip(
            product([True, False], repeat=2), esperados
        ):
            assert R3.verificar({"t": t, "z": z}) == esperado

    def test_regla_r4(self):
        esperados = [True, False, True, True]

        for (e, m), esperado in zip(
            product([True, False], repeat=2), esperados
        ):
            assert R4.verificar({"e": e, "m": m}) == esperado

    def test_motor_reglas(self):
        valuacion = {
            "a": True,
            "i": False,
            "f": True,
            "p": False,
            "D5": True,
            "t": True,
            "z": True,
            "e": True,
            "m": False
        }

        resultado = MotorReglas().evaluar_todas(valuacion)

        assert resultado["cumplidas"] == ["R2", "R3"]
        assert resultado["violadas"] == ["R1", "R4"]
