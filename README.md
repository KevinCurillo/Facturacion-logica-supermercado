# Motor de reglas de facturación con lógica proposicional

Proyecto final de **Matemática Discreta I**, Grupo 6, Carrera de Software, ESPOCH (PAO 3, septiembre 2026 a febrero 2027).

## Propósito

Un sistema de facturación para supermercado en el que las reglas tributarias y comerciales no están escritas como `if` dispersos, sino como **fórmulas de lógica proposicional y de predicados**. El programa evalúa cada regla sobre la compra, calcula la factura y muestra la tabla de verdad de cada regla para comprobar que el código se comporta como el modelo matemático.

## Base matemática discreta

| Regla | Fórmula | Significado |
|---|---|---|
| R1 | a → i | Si el total supera $50 (a), el cliente debe identificarse (i). |
| R2 | ∀x ∈ C ((f ∧ ¬Promo(x)) → D5(x)) | Con tarjeta de fidelidad (f) y producto sin promoción, se aplica 5 % de descuento. |
| R3 | ∀x ∈ C (Tarifa0(x) → IVA0(x)) | Un producto con tarifa 0 se factura con IVA 0 %. En el código: t → z. |
| R4 | (∃x ∈ C Alcohol(x)) → MayorEdad(c) | Si hay alcohol en el carrito, el cliente debe ser mayor de edad. En el código: e → m. |

- **Lógica proposicional**: fórmulas como árboles (`Var`, `Not`, `And`, `Or`, `Implica`) evaluadas con una valuación.
- **Predicados y cuantificadores** sobre el carrito, que es un dominio finito: `ParaTodo` (∀) y `Existe` (∃).
- **Tablas de verdad** de 2ⁿ filas generadas automáticamente.
- **Unidad 4, anillo booleano ℤ₂**: cada fórmula también se evalúa como polinomio módulo 2:
  ¬p = 1 ⊕ p, p ∧ q = p·q, p ∨ q = p ⊕ q ⊕ p·q, p → q = 1 ⊕ p ⊕ p·q.

El núcleo lógico está programado desde cero con programación orientada a objetos, sin bibliotecas de lógica.

## Estructura

```
config/configuracion.json   Parámetros del negocio (límite $50, IVA, descuento, catálogo, reglas activas)
src/logica/                 Núcleo lógico: formulas.py, cuantificadores.py, tabla_verdad.py
src/modelos.py              Producto, Cliente y Carrito
src/reglas.py               Regla, MotorReglas y las reglas R1 a R4
src/configuracion.py        Lectura del archivo de configuración
src/facturacion.py          Cálculo de la factura (descuentos, IVA, total y verificación de reglas)
app.py                      Interfaz de demostración en Streamlit
tests/                      Pruebas automatizadas con pytest
scripts/medir_tiempos.py    Medición del tiempo de generación de tablas de verdad
docs/final/                 Informe final en PDF y sus fuentes
```

## Instalación

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/KevinCurillo/Facturacion-logica-supermercado.git
cd Facturacion-logica-supermercado
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecución

```bash
streamlit run app.py
```

Se abre en el navegador (por defecto en http://localhost:8501).

## Pruebas (un solo comando)

```bash
pytest --cov=src
```

Corre todas las pruebas y muestra la cobertura del paquete `src`. Para ver las líneas sin cubrir: `pytest --cov=src --cov-report=term-missing`.

Medición de tiempos (opcional): `python -m scripts.medir_tiempos`.

## Bibliotecas externas

Solo para interfaz y pruebas, nunca para resolver la parte lógica:

- `streamlit`: interfaz web.
- `pytest` y `pytest-cov`: pruebas y cobertura.

## Integrantes

| Integrante | Rol |
|---|---|
| Kevin Curillo | Líder / Product Owner y Full Stack / UI |
| José Gómez | Matemático / Modelador formal |
| Melanie Miranda | Desarrolladora de algoritmos |
| Santiago Villacrés | QA / Verificador |
| Juan Chuchuca | Documentador / DevOps |

Docente: Lcda. Miriam Ávila, Mg.
