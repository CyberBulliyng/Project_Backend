# app/models/value_objects.py
from dataclasses import dataclass
from decimal import Decimal

@dataclass
class Price:
    kopecks: int
    currency: str = "RUB"

    def __composite_values__(self):
        return self.kopecks, self.currency

    def to_rubles(self) -> Decimal:
        return Decimal(self.kopecks) / 100

    @classmethod
    def from_rubles(cls, rubles: Decimal, currency: str = "RUB") -> "Price":
        return cls(kopecks=int(rubles * 100), currency=currency)