
import math

"""Manages the available financial resources and transactions during a battle."""
class Presupuesto:
    def __init__(self, saldo):
        if (
            not isinstance(saldo, (int, float))
            or isinstance(saldo, bool)
            or not math.isfinite(saldo)
            or saldo < 0
        ):
            raise ValueError("El saldo debe ser numerico, finito y no negativo")

        self.saldo = saldo

    def gastar(self, cantidad):
        if (
            not isinstance(cantidad, (int, float))
            or isinstance(cantidad, bool)
            or not math.isfinite(cantidad)
            or cantidad < 0
        ):
            raise ValueError("La cantidad debe ser numerica, finita y no negativa")

        nuevo_saldo = self.saldo - cantidad

        if nuevo_saldo < 0:
            raise ValueError("El saldo disponible no alcanza para realizar el gasto")

        self.saldo = nuevo_saldo

    def ingresar(self, cantidad):
        if (
            not isinstance(cantidad, (int, float))
            or isinstance(cantidad, bool)
            or not math.isfinite(cantidad)
            or cantidad < 0
        ):
            raise ValueError("La cantidad debe ser numerica, finita y no negativa")

        self.saldo += cantidad
