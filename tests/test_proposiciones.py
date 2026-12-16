
from itertools import product
from src.logica.formulas import Var, Not, And, Or, Implica
from src.logica.cuantificadores import Predicado, ParaTodo, Existe
from src.logica.tabla_verdad import TablaVerdad
from src.modelos import Producto, Carrito
from src.reglas import R1, R2, R3, R4 # AGREGADA EN FASE PRUEBAS


class TestFormulas:

    def test_prop1_contrarreciproca(self):
        a, i = Var("a"), Var("i")

        original = Implica(a, i)
        contrarreciproca = Implica(Not(i), Not(a))

        for fila in TablaVerdad(original).generar():
            v = fila["valuacion"]
            assert original.evaluar(v) == contrarreciproca.evaluar(v)

    #def test_prop4_z2(self):
        #a, i = Var("a"), Var("i")
        #f, p, d5 = Var("f"), Var("p"), Var("D5")

        #formulas = [
            #Not(a),
            #And(a, i),
            #Or(a, i),
            #Implica(a, i),
            #Implica(And(f, Not(p)), d5)
        #]

        #for formula in formulas:
            #for fila in TablaVerdad(formula).generar():
                #assert int(fila["resultado"]) == fila["resultado_z2"]

    # SOLUCION ERROR ANTIGUO

    def test_prop4_z2(self):
        for regla in [R1, R2, R3, R4]:
            tabla = TablaVerdad(regla.formula)
            
        for fila in tabla.generar():
            assert int(fila["resultado"]) == fila["resultado_z2"]


class TestCuantificadores:

    def test_prop2_cuantificadores(self):
        predicado = Predicado("Tarifa0", lambda p: p.tarifa0)

        for n in range(6):
            for valores in product([True, False], repeat=n):
                carrito = Carrito()

                for j, valor in enumerate(valores):
                    carrito.agregar(
                        Producto(f"P{j}", 1, tarifa0=valor)
                    )

                assert ParaTodo(carrito, predicado).evaluar() == all(valores)
                assert Existe(carrito, predicado).evaluar() == any(valores)

    def test_prop3_de_morgan(self):
        p = Predicado("Tarifa0", lambda x: x.tarifa0)
        no_p = Predicado("NoTarifa0", lambda x: not x.tarifa0)

        for n in range(6):
            for valores in product([True, False], repeat=n):
                carrito = Carrito()

                for j, valor in enumerate(valores):
                    carrito.agregar(
                        Producto(f"P{j}", 1, tarifa0=valor)
                    )

                assert (not ParaTodo(carrito, p).evaluar()) == Existe(carrito, no_p).evaluar()

                assert (not Existe(carrito, p).evaluar()) == ParaTodo(carrito, no_p).evaluar()
