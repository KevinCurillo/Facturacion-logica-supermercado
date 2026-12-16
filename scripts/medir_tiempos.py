"""
Mide el tiempo de TablaVerdad.generar() para 2, 4, 8, 12 y 16 variables.

Se ejecuta desde la carpeta raíz del proyecto:
    python -m scripts.medir_tiempos
Los resultados se guardan en scripts/resultados_tiempos.csv.
"""
from time import perf_counter
from statistics import mean
from src.logica.formulas import Var, And
from src.logica.tabla_verdad import TablaVerdad
import csv


def construir_formula(n):
    formula = Var("p1")

    for i in range(2, n + 1):
        formula = And(formula, Var(f"p{i}"))

    return formula


resultados = []

print("\nMEDICION DE TIEMPOS DE EJECUCION")
print("-" * 55)
print(f"{'Variables':<12}{'Filas':<12}{'Tiempo (ms)':<20}")
print("-" * 55)

for n in [2, 4, 8, 12, 16]:

    formula = construir_formula(n)
    tabla = TablaVerdad(formula)
    tiempos = []

    for _ in range(5):
        inicio = perf_counter()
        filas = tabla.generar()
        fin = perf_counter()

        tiempos.append((fin - inicio) * 1000)

        assert len(filas) == 2 ** n
        del filas

    promedio = mean(tiempos)

    resultados.append([n, 2 ** n, promedio])

    print(f"{n:<12}{2 ** n:<12}{promedio:<20.6f}")

print("-" * 55)

with open("scripts/resultados_tiempos.csv", "w", newline="") as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow(["Variables", "Filas", "Tiempo_ms"])
    escritor.writerows(resultados)

print("Resultados guardados correctamente.")
