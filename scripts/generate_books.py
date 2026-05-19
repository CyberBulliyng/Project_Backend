#!/usr/bin/env python
"""
Скрипт для генерации тестовых книг и добавления их в базу данных
"""

import sys
import os
import asyncio
import random
from decimal import Decimal

# Добавляем корневую папку проекта в PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.book import Book
from app.models.author import Author
from sqlalchemy import select, func

# Данные для генерации
TITLES = [
    "Война и мир", "Преступление и наказание", "Анна Каренина", "Мастер и Маргарита",
    "Евгений Онегин", "Мёртвые души", "Тихий Дон", "Доктор Живаго",
    "Собачье сердце", "Горе от ума", "Отцы и дети", "Обломов",
    "Чевенгур", "Котлован", "Двенадцать стульев", "Золотой телёнок",
    "Пикник на обочине", "Понедельник начинается в субботу", "Ночной дозор",
    "Generation П", "Чапаев и Пустота", "Географ глобус пропил",
    "Санькя", "Обитель", "Зулейха открывает глаза"
]

AUTHORS = [
    "Лев Толстой", "Фёдор Достоевский", "Михаил Булгаков", "Александр Пушкин",
    "Николай Гоголь", "Михаил Шолохов", "Борис Пастернак", "Иван Тургенев",
    "Иван Гончаров", "Андрей Платонов", "Илья Ильф", "Евгений Петров",
    "Аркадий Стругацкий", "Борис Стругацкий", "Сергей Лукьяненко", "Виктор Пелевин",
    "Алексей Иванов", "Захар Прилепин", "Гузель Яхина"
]

DESCRIPTIONS = [
    "Классическое произведение русской литературы",
    "Великий роман, который должен прочитать каждый",
    "Бестселлер по версии читателей",
    "Книга года по версии литературной премии",
    "Философская притча в форме романа",
    "Остроумная сатира на общество",
    "Трогательная история о любви и судьбе",
    "Захватывающий детектив с неожиданной развязкой",
    "Фантастический роман о будущем",
    "Историческая эпопея в двух томах"
]

YEARS = list(range(1850, 2025))

async def get_or_create_author(db: AsyncSession, author_name: str) -> Author:
    result = await db.execute(select(Author).where(Author.name == author_name))
    author = result.scalar_one_or_none()
    if not author:
        author = Author(
            name=author_name,
            bio=f"Известный {'русский' if random.random() > 0.3 else 'советский'} писатель",
        )
        db.add(author)
        await db.flush()
        print(f"  ➕ Создан новый автор: {author_name}")
    else:
        print(f"  ✓ Найден автор: {author_name}")
    return author

async def generate_books(count: int = 50):
    print(f"\n📚 Начинаем генерацию {count} книг...")
    print("-" * 50)

    async with AsyncSessionLocal() as db:
        books_created = 0
        books_skipped = 0

        for i in range(count):
            title = random.choice(TITLES)
            title_with_number = f"{title} {i+1}"
            author_name = random.choice(AUTHORS)
            year = random.choice(YEARS)
            pages = random.randint(150, 800)
            isbn = f"978-5-{random.randint(10000, 99999)}-{random.randint(100, 999)}-{random.randint(0, 9)}"
            description = random.choice(DESCRIPTIONS)
            stock = random.randint(0, 100)
            # Цена в рублях (для удобства)
            price_rub = Decimal(str(random.randint(300, 3000) / 100)).quantize(Decimal('0.01'))
            price_kopecks = int(price_rub * 100)   # конвертация в копейки
            is_electronic = random.choice([True, False])   # случайный тип

            existing = await db.execute(select(Book).where(Book.isbn == isbn))
            if existing.scalar_one_or_none():
                print(f"  ⏭️  Книга '{title_with_number}' с ISBN {isbn} уже существует, пропускаем")
                books_skipped += 1
                continue

            author = await get_or_create_author(db, author_name)

            book = Book(
                title=title_with_number,
                author_id=author.id,
                year=year,
                pages=pages,
                isbn=isbn,
                description=description,
                stock=stock,
                price_kopecks=price_kopecks,        # новое поле
                price_currency="RUB",
                is_electronic=is_electronic         # новое поле
            )
            db.add(book)
            books_created += 1
            print(f"  ✅ [{i+1}/{count}] {title_with_number} - {author_name} ({year}) - {price_rub} RUB (копейки: {price_kopecks}, эл.: {is_electronic})")

            if books_created % 10 == 0:
                await db.commit()
                print(f"  📝 Промежуточный коммит: {books_created} книг добавлено")

        await db.commit()
        print("-" * 50)
        print(f"\n📊 Статистика генерации:")
        print(f"   ✅ Создано книг: {books_created}")
        print(f"   ⏭️  Пропущено (дубликаты): {books_skipped}")
async def show_books_stats():
    """Показать статистику по книгам в базе данных"""
    async with AsyncSessionLocal() as db:
        # Общее количество книг
        result = await db.execute(select(Book))
        books = result.scalars().all()
        total_books = len(books)
        
        print("\n📊 Статистика базы данных:")
        print(f"   📚 Всего книг: {total_books}")
        
        if total_books > 0:
            # Средняя цена
            avg_price = sum(book.price_amount for book in books) / total_books
            print(f"   💰 Средняя цена: {avg_price:.2f} RUB")
            
            # Общий запас
            total_stock = sum(book.stock for book in books)
            print(f"   📦 Общий запас: {total_stock} шт.")
            
            # Диапазон годов
            years = sorted(set(book.year for book in books))
            print(f"   📅 Диапазон годов: {min(years)} - {max(years)}")
            
            # Книги в наличии и нет
            in_stock = sum(1 for book in books if book.stock > 0)
            print(f"   📖 Книг в наличии: {in_stock}")
            print(f"   📕 Книг нет в наличии: {total_books - in_stock}")

async def clear_books():
    """Очистить все книги из базы данных"""
    print("\n⚠️  ВНИМАНИЕ: Вы собираетесь удалить ВСЕ книги из базы данных!")
    confirm = input("Введите 'YES' для подтверждения: ")
    
    if confirm != "YES":
        print("❌ Операция отменена")
        return
    
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Book))
        books = result.scalars().all()
        count = len(books)
        
        for book in books:
            await db.delete(book)
        
        await db.commit()
        print(f"✅ Удалено {count} книг")

async def main():
    """Основная функция"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Генерация тестовых книг")
    parser.add_argument("--count", "-c", type=int, default=50, help="Количество книг для генерации")
    parser.add_argument("--clear", action="store_true", help="Очистить все книги перед генерацией")
    parser.add_argument("--stats", action="store_true", help="Показать статистику")
    
    args = parser.parse_args()
    
    if args.stats:
        await show_books_stats()
    elif args.clear:
        await clear_books()
    else:
        if args.clear:
            await clear_books()
        await generate_books(args.count)
        await show_books_stats()

if __name__ == "__main__":
    asyncio.run(main())