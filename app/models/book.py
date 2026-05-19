from sqlalchemy import String, Integer, ForeignKey, Boolean
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
from sqlalchemy.orm import composite, Mapped, mapped_column, relationship
from .value_objects import Price

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    year: Mapped[int]
    pages: Mapped[int]
    isbn: Mapped[str | None] = mapped_column(String(20), unique=True)
    description: Mapped[str | None] = mapped_column(String(2000))

    price_kopecks: Mapped[int] = mapped_column(Integer)
    price_currency: Mapped[str] = mapped_column(String(3), default="RUB")

    price = composite(Price, price_kopecks, price_currency)

    is_electronic: Mapped[bool] = mapped_column(Boolean, default=False)
    stock: Mapped[int] = mapped_column(default=0)

    @property
    def price_amount(self) -> Decimal:
        # Используем объект Price для конвертации
        return self.price.to_rubles()

    author: Mapped["Author"] = relationship("Author", back_populates="books")