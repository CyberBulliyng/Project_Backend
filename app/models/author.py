from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Author(Base):
    __tablename__ = "authors"

    name: Mapped[str] = mapped_column(String(255), unique=True)
    bio: Mapped[str | None] = mapped_column(String(1000))

    books: Mapped[list["Book"]] = relationship("Book", back_populates="author")