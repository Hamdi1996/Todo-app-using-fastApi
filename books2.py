from fastapi import  FastAPI, Body, Path, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from starlette import status

app = FastAPI()

class Book:
    id: int
    title: str
    authoir: str
    description: str
    rating: float 
    def __init__(self, id: int, title: str, authoir: str, description: str, rating: float):
        self.id = id
        self.title = title
        self.authoir = authoir
        self.description = description
        self.rating = rating

class BookRequest(BaseModel):
    id: Optional[int] = Field(description="The ID of the book", default=None)
    title: str = Field(min_length=3)
    authoir: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    rating: float = Field(gt=0, lt=5, description="Rating between 0 and 5")
    
    model_config = {
        'json_schema_extra': {
            'example': {
                'id': 1,
                'title': 'Book Title',
                'authoir': 'Author Name',
                'description': 'A brief description of the book.',
                'rating': 4.5
            }
        }
    }

BOOKS = [
    Book(1, 'Book 1', 'Author 1', 'Description 1', 4.5),
    Book(2, 'Book 2', 'Author 2', 'Description 2', 4.0),
    Book(3, 'Book 3', 'Author 3', 'Description 3', 5.0),
    Book(4, 'Book 4', 'Author 4', 'Description 4', 3.5),
    Book(5, 'Book 5', 'Author 5', 'Description 5', 4.8),
    Book(6, 'Book 6', 'Author 6', 'Description 6', 4.2),
    Book(7, 'Book 7', 'Author 7', 'Description 7', 4.9),
]

@app.get('/books', status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS


@app.get('/books/{book_id}', status_code=status.HTTP_200_OK)
async def read_book(book_id: int=Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

@app.get('/books/', status_code=status.HTTP_200_OK)
async def read_book_by_rating(book_rating: float = Query(gt=0, lt=5)):
    books_to_return = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_to_return.append(book)
    return books_to_return


@app.post('/create-book', status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest):
    new_book = Book(**book_request.dict())
    BOOKS.append(new_book)

def find_book_by_id(book: Book):
    book.id =1 if len(BOOKS) == 0 else BOOKS[-1].id+1
    return book

@app.put('/books/update-book', status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book: BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] = book
            book_changed = True
    if not book_changed:
        raise HTTPException(status_code=404, detail="Book not found")

@app.delete('/books/delete-book/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            book_changed = True
            break
    if not book_changed:
        raise HTTPException(status_code=404, detail="Book not found")

 