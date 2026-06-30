from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

with app.app_context():
    db.create_all()

@app.route('/books/add', methods=['POST'])
def add_book():

    data = request.get_json()

    title = data.get('title')
    description = data.get('description')

    if not title or not description: 
        return jsonify({"error":"title or description is missing."}), 400

    new_book = Book(title=title, description=description)

    try:
        db.session.add(new_book)
        db.session.commit()
        return jsonify({"message":f"book: {title} successfully added!"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error":"book not added"}), 500


@app.route('/books', methods=['GET'])
def list_books():
    books = db.session.execute(db.select(Book)).scalars().all()
    
    books_list = []
    for book in books:
        books_list.append({
            "id": book.id,
            "title": book.title,
            "description": book.description
        })
        
    return jsonify(books_list), 200

@app.route('/books/edit/<int:book_id>', methods=['POST'])
def edit_book(book_id):
    book = db.session.get(Book, book_id)
    
    if not book:
        return jsonify({"error": "Book not found"}), 404

    data = request.get_json()

    book.title = data.get("title", book.title)
    book.description = data.get("description", book.description)

    try: 
        db.session.commit()
        return jsonify({"message": "Book updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update"})

@app.route('/books/delete/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    
    if not book:
        return jsonify({"error": "Book not found"}), 404

    try: 
        db.session.delete(book)
        db.session.commit()
        return jsonify({"message": "Book deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete"})


if __name__ == "__main__":
    app.run(debug=True)
