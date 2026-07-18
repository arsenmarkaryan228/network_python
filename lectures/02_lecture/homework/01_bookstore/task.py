from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional

# ═══════════════════════════════════════════════════════════
# МОДЕЛИ
# ═══════════════════════════════════════════════════════════


class Category(BaseModel):

    id: int
    name: str = Field(min_length=1, max_length=50)


class CategoryCreate(BaseModel):

    name: str = Field(min_length=1, max_length=50)
    model_config = {"extra": "forbid"}


def _validate_isbn(value: str) -> str:
    digits = value.replace("-", "")
    if not digits.isdigit() or len(digits) not in (10, 13):
        raise ValueError("isbn должен содержать 10 или 13 цифр")
    return value


class Book(BaseModel):

    id: int
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1900, le=2025)
    year: int = Field(ge=0, le=2025)
    isbn: str
    price: float = Field(gt=0)
    category_id: Optional[int] = None


class BookCreate(BaseModel):

    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1900, le=2025)
    year: int = Field(ge=0, le=2025)
    isbn: str
    price: float = Field(gt=0)
    category_id: Optional[int] = None

    @field_validator("isbn")
    @classmethod
    def check_isbn(cls, value: str) -> str:
        return _validate_isbn(value)
# ═══════════════════════════════════════════════════════════
# ИСКЛЮЧЕНИЯ
# ═══════════════════════════════════════════════════════════


class BookNotFoundException(HTTPException):
    code = "NOT_FOUND"

    def __init__(self):
        super().__init__(
            status_code=404,
            detail="Book not found"
        )


class DuplicateIsbnException(HTTPException):
    code = "DUPLICATE_ISBN"

    def __init__(self):
        super().__init__(
            status_code=409,
            detail="ISBN Already exists",
        )


# ═══════════════════════════════════════════════════════════
# ПРИЛОЖЕНИЕ
# ═══════════════════════════════════════════════════════════
app = FastAPI(title="Bookstore API")

BOOKS: list[dict] = []
CATEGORIES: list[dict] = []

book_id = 0
category_id = 0

# ═══════════════════════════════════════════════════════════
# КАТЕГОРИИ
# ═══════════════════════════════════════════════════════════


@app.exception_handler(BookNotFoundException)
def handle_book_not_found(request: Request, exc: BookNotFoundException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "code": exc.code},
    )


@app.exception_handler(DuplicateIsbnException)
def handle_duplicate_isbn(request: Request, exc: DuplicateIsbnException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "code": exc.code},
    )


@app.get("/categories")
def list_categories():
    return CATEGORIES


@app.post("/categories", status_code=201)
def create_category(category: CategoryCreate):
    global category_id

    new_category = {
        "id": category_id,
        "name": category.name
    }

    CATEGORIES.append(new_category)
    category_id += 1
    return new_category


# ═══════════════════════════════════════════════════════════
# CRUID КНИГ
# ═══════════════════════════════════════════════════════════


@app.get("/books")
def list_books(category_id: Optional[int] = None, year: Optional[int] = None):
    result = BOOKS.copy()

    if category_id is not None:
        result = [
            book for book in result
            if book.get("category_id") == category_id
        ]

    if year is not None:
        result = [
            book for book in result
            if book.get("year") == year
        ]

    return result


@app.get("/books/search")
def search_books(query: str):
    low_query = query.lower()
    result = [
        book for book in BOOKS
        if low_query in book["title"].lower()
        or low_query in book["author"].lower()
    ]
    return result


@app.get("/books/{book_id}")
def get_book(book_id: int):
    res = None
    for book in BOOKS:
        if book["id"] == book_id:
            res = book
            break
    if res == None:
        raise BookNotFoundException()
    else:
        return res


@app.post("/books", status_code=201)
def create_book(book: BookCreate):
    """POST /books — создать книгу.
    Проверять уникальность ISBN. Если дубликат — DuplicateIsbnException.
    """

    global book_id

    for exbook in BOOKS:
        if book.isbn == exbook["isbn"]:
            raise DuplicateIsbnException()

    new_book = {
        "id": book_id,
        "title": book.title,
        "author": book.author,
        "year": book.year,
        "isbn": book.isbn,
        "price": book.price,
        "category_id": book.category_id
    }

    BOOKS.append(new_book)
    book_id += 1

    return new_book


@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookCreate):
    """PUT /books/{id} — полностью обновить книгу."""

    index = None
    for i, exbook in enumerate(BOOKS):
        if exbook["id"] == book_id:
            index = i
            break

    if index == None:
        raise BookNotFoundException()
    for i, ex_book in enumerate(BOOKS):
        if index != i and ex_book["isbn"] == book.isbn:
            raise DuplicateIsbnException()

    updated_book = {
        "id": book_id,
        "title": book.title,
        "author": book.author,
        "year": book.year,
        "isbn": book.isbn,
        "price": book.price,
        "category_id": book.category_id
    }

    BOOKS[index] = updated_book
    return updated_book


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    index = None
    for i, book in enumerate(BOOKS):
        if book["id"] == book_id:
            index = i
            break
    if index == None:
        raise BookNotFoundException()
    BOOKS.pop(index)
    return
