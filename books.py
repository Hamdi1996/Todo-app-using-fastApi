from fastapi import Body,FastAPI

app = FastAPI()

BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'Science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'Fiction'},
    {'title': 'Title Three', 'author': 'Author Three', 'category': 'History'},
    {'title': 'Title Four', 'author': 'Author Four', 'category': 'Technology'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'Philosophy'},
]

@app.get('/books')
async def read_all_books():
    return BOOKS

@app.get('/books/{book_id}')
async def read_book(book_id: int):
    if 0 <= book_id < len(BOOKS):
        return BOOKS[book_id]
    else:
        return {'error': 'Book not found'}

@app.post('/books/create_book')
async def create_book(new_book=Body()):
    BOOKS.append(new_book)

@app.put('/books/update_book')
async def update_book(updated_book=Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i]['title'].casefold() == updated_book['title'].casefold():
            BOOKS[i] = updated_book
            return BOOKS[i]
    return {'error': 'Book not found'}

@app.delete('/books/delete_book/{book_title}')
async def delete_book(book_title: str):
    for i in range(len(BOOKS)):
        if BOOKS[i]['title'].casefold() == book_title.casefold():
            BOOKS.pop(i)
            return {'message': 'Book deleted successfully'}
    return {'error': 'Book not found'}
