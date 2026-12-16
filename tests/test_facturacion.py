
import pytest

from src.modelos import Producto, Cliente, Carrito
from src.facturacion import Factura
from src.configuracion import Configuracion


class TestFacturacion:

    def test_compra_sin_descuento(self):
        cliente = Cliente("Cliente A")
        carrito = Carrito([Producto("Detergente", 20)])
        factura = Factura(cliente, carrito, Configuracion())

        assert factura.subtotal() == pytest.approx(20)
        assert factura.descuento() == pytest.approx(0)
        assert factura.iva() == pytest.approx(3)
        assert factura.total() == pytest.approx(23)

    def test_compra_con_descuento(self):
        cliente = Cliente("Cliente B", tiene_tarjeta=True)

        carrito = Carrito([
            Producto("Arroz", 20, tarifa0=True),
            Producto("Detergente", 20)
        ])

        factura = Factura(cliente, carrito, Configuracion())

        assert factura.subtotal() == pytest.approx(40)
        assert factura.descuento() == pytest.approx(2)
        assert factura.iva() == pytest.approx(2.85)
        assert factura.total() == pytest.approx(40.85)

    def test_producto_en_promocion(self):
        cliente = Cliente("Cliente C", tiene_tarjeta=True)
        carrito = Carrito([
            Producto("Gaseosa", 40, promo=True)
        ])

        factura = Factura(cliente, carrito, Configuracion())

        assert factura.subtotal() == pytest.approx(40)
        assert factura.descuento() == pytest.approx(0)
        assert factura.iva() == pytest.approx(6)
        assert factura.total() == pytest.approx(46)

    def test_factura_vacia(self):
        factura = Factura(Cliente("Prueba"), Carrito())

        assert factura.subtotal() == 0
        assert factura.descuento() == 0
        assert factura.iva() == 0
        assert factura.total() == 0

    def test_limite_exacto_50(self):
        carrito = Carrito([
            Producto("Arroz", 50, tarifa0=True)
        ])

        factura = Factura(Cliente("Prueba"), carrito)

        assert factura.total() == 50
        assert factura.valuacion["a"] is False
        assert factura.es_valida() is True

    def test_productos_tarifa_cero(self):
        carrito = Carrito([
            Producto("Arroz", 10, tarifa0=True),
            Producto("Leche", 5, tarifa0=True)
        ])

        factura = Factura(Cliente("Prueba"), carrito)

        assert factura.todo_tarifa_cero() is True
        assert factura.iva() == 0
        assert factura.total() == 15

    def test_carrito_sin_alcohol(self):
        cliente = Cliente("Prueba", edad=17)
        carrito = Carrito([Producto("Pan", 5)])

        factura = Factura(cliente, carrito)

        assert factura.valuacion["e"] is False
        assert factura.es_valida() is True

    def test_alcohol_menor_edad(self):
        cliente = Cliente("Prueba", edad=17)
        carrito = Carrito([
            Producto("Cerveza", 10, alcohol=True)
        ])

        factura = Factura(cliente, carrito)

        assert factura.valuacion["e"] is True
        assert factura.resultados["R4"] is False
        assert factura.es_valida() is False
        assert factura.motivos_rechazo()

    def test_compra_mayor_50_sin_identificacion(self):
        carrito = Carrito([
            Producto("Arroz", 60, tarifa0=True)
        ])

        factura = Factura(Cliente("Prueba"), carrito)

        assert factura.valuacion["a"] is True
        assert factura.resultados["R1"] is False
        assert factura.es_valida() is False
        assert factura.motivos_rechazo()
