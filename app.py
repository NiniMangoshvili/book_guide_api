from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

DATA_FILE = "books.json"

#მონაცემების წაკითხვა
def load_books():
    if not os.path.exists(DATA_FILE):
        return []
        with open(DATA_FILE,"r", encoding="utf-8") as book_file:
            return json.load(book_file)

#მონაცემთა შენახვა
def save_books(books):
    with open(DATA_FILE, "w", encoding="utf-8") as book_file:
        json.dump(books, book_file, indent=4, ensure_ascii=False)

# ყველა წიგნის სია
@app.route('/books', methods=['GET'])
def get_books():
    return jsonify(load_books())

# კონკრეტული წიგნი ID-ით
@app.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)
    if book:
        return jsonify(book)
    return jsonify({'error': 'წიგნი ვერ მოიძებნა'}), 404

# ახალი წიგნის დამატება
@app.route('/books', methods=['POST'])
def add_book():
    new_book = request.get_json()
    books = load_books()

    # შეამოწმეთ, უკვე არსებობს თუ არა ID
    if any(b['id'] == new_book['id'] for b in books):
        return jsonify({'error': 'ეს ID უკვე არსებობს'}), 400

    books.append(new_book)
    save_books(books)
    return jsonify(new_book), 201

# არსებული წიგნის განახლება
@app.route('/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)

    if not book:
        return jsonify({'error': 'წიგნი ვერ მოიძებნა'}), 404

    update = request.get_json()
    for key in ['title', 'author', 'rate', 'status', 'genre', 'year_published']:
        if key in update:
            book[key] = update[key]

    save_books(books)
    return jsonify(book)

# წიგნის წაშლა
@app.route('/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    books = load_books()
    book = next((b for b in books if b['id'] == book_id), None)

    if not book:
        return jsonify({'error': 'წიგნი ვერ მოიძებნა'}), 404

    books.remove(book)
    save_books(books)
    return jsonify({'message': 'წიგნი წარმატებით წაიშალა'})

# წიგნები სტატუსის მიხედვით
@app.route('/books/status/<status>', methods=['GET'])
def filter_by_status(status):
    books = load_books()
    filtered = [b for b in books if b['status'].lower() == status.lower()]
    return jsonify(filtered)

# წიგნები ჟანრის მიხედვით
@app.route('/books/genre/<genre>', methods=['GET'])
def filter_by_genre(genre):
    books = load_books()
    filtered = [b for b in books if b.get('genre', '').lower() == genre.lower()]
    return jsonify(filtered)

# Flask აპის გაშვება
if __name__ == '__main__':
    app.run(debug=True)
