"""Modelos de dominio para el sistema de facturación inteligente.

Define las entidades principales usadas por el motor lógico y el módulo de
facturación: ``Producto``, ``Cliente`` y ``Carrito``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Producto:
    """Representa un producto dentro del carrito de compras.

    Attributes:
        nombre: Nombre descriptivo del producto.
        precio: Precio unitario del producto en dólares (no negativo).
        cantidad: Número de unidades del producto (entero no negativo).
        tarifa0: Indica si el producto grava tarifa 0% de IVA.
        promo: Indica si el producto aplica a promoción / descuento (D5).
        alcohol: Indica si el producto contiene alcohol.
    """

    nombre: str
    precio: float
    cantidad: int = 1
    tarifa0: bool = False
    promo: bool = False
    alcohol: bool = False

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise ValueError("El nombre del producto no puede estar vacío.")
        if self.precio < 0:
            raise ValueError("El precio del producto no puede ser negativo.")
        if self.cantidad < 0:
            raise ValueError("La cantidad del producto no puede ser negativa.")

    def subtotal(self) -> float:
        """Calcula el subtotal correspondiente a este producto (precio * cantidad)."""
        return round(self.precio * self.cantidad, 2)

    def __str__(self) -> str:
        etiquetas = []
        if self.tarifa0:
            etiquetas.append("IVA 0%")
        if self.promo:
            etiquetas.append("Promo")
        if self.alcohol:
            etiquetas.append("Alcohol")
        sufijo = f" [{', '.join(etiquetas)}]" if etiquetas else ""
        return f"{self.nombre} x{self.cantidad} (${self.precio:.2f} c/u){sufijo}"


@dataclass
class Cliente:
    """Representa al cliente que realiza la compra.

    Attributes:
        nombre: Nombre completo del cliente.
        identificacion: Número de cédula, RUC o pasaporte (vacío si es consumidor final).
        edad: Edad del cliente en años (no negativa).
        tiene_tarjeta: Indica si el cliente posee tarjeta de afiliación / descuento.
    """

    nombre: str
    identificacion: str = ""
    edad: int = 18
    tiene_tarjeta: bool = False

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise ValueError("El nombre del cliente no puede estar vacío.")
        if self.edad < 0:
            raise ValueError("La edad del cliente no puede ser negativa.")

    def es_mayor_de_edad(self) -> bool:
        """Devuelve True si el cliente tiene 18 años o más; False en caso contrario."""
        return self.edad >= 18

    def __str__(self) -> str:
        id_texto = self.identificacion if self.identificacion.strip() else "Consumidor Final"
        tarjeta = "Sí" if self.tiene_tarjeta else "No"
        return f"{self.nombre} | ID: {id_texto} | Edad: {self.edad} | Tarjeta: {tarjeta}"


@dataclass
class Carrito:
    """Contenedor de los productos seleccionados por el cliente.

    Attributes:
        productos: Lista de objetos ``Producto`` agregados al carrito.
    """

    productos: List[Producto] = field(default_factory=list)

    def agregar(self, producto: Producto) -> None:
        """Agrega un objeto ``Producto`` a la lista del carrito."""
        if not isinstance(producto, Producto):
            raise TypeError("Solo se pueden agregar instancias de Producto al carrito.")
        self.productos.append(producto)

    def subtotal(self) -> float:
        """Calcula el subtotal acumulado de todos los productos del carrito."""
        return round(sum(p.precio * p.cantidad for p in self.productos), 2)

    def esta_vacio(self) -> bool:
        """Devuelve True si el carrito no contiene productos; False en caso contrario."""
        return len(self.productos) == 0

    def __len__(self) -> int:
        return len(self.productos)

    def __iter__(self):
        return iter(self.productos)

    def __str__(self) -> str:
        if self.esta_vacio():
            return "Carrito vacío"
        lineas = [f"- {producto}" for producto in self.productos]
        lineas.append(f"Subtotal: ${self.subtotal():.2f}")
        return "\n".join(lineas)
