
from src.modelos import Producto, Carrito, Cliente
from src.logica.cuantificadores import Predicado, ParaTodo, Existe


class TestCasosLimite:

    def test_carrito_vacio(self):
        carrito = Carrito()

        assert carrito.esta_vacio() is True
        assert carrito.subtotal() == 0

    def test_subtotal_exacto_50(self):
        carrito = Carrito()
        carrito.agregar(Producto("Arroz", 25, cantidad=2))

        assert carrito.subtotal() == 50
        assert (carrito.subtotal() > 50) is False

    def test_todos_tarifa_cero(self):
        carrito = Carrito()
        carrito.agregar(Producto("Arroz", 10, tarifa0=True))
        carrito.agregar(Producto("Leche", 5, tarifa0=True))

        predicado = Predicado("Tarifa0", lambda p: p.tarifa0)

        assert ParaTodo(carrito, predicado).evaluar() is True

    def test_sin_alcohol(self):
        carrito = Carrito()
        carrito.agregar(Producto("Pan", 2))
        carrito.agregar(Producto("Leche", 3))

        predicado = Predicado("Alcohol", lambda p: p.alcohol)

        assert Existe(carrito, predicado).evaluar() is False

    def test_limite_mayoria_edad(self):
        menor = Cliente("Cliente A", edad=17)
        mayor = Cliente("Cliente B", edad=18)

        assert menor.es_mayor_de_edad() is False
        assert mayor.es_mayor_de_edad() is True
