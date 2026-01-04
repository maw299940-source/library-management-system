# routes/books.py
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models.book import Book
from datetime import datetime

books_bp = Blueprint('books', __name__)


@books_bp.route('/', methods=['GET'])
def get_books():
    try:
        # 分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')

        # 构建查询
        query = Book.query

        if search:
            query = query.filter(
                Book.title.ilike(f'%{search}%') |
                Book.author.ilike(f'%{search}%') |
                Book.isbn.ilike(f'%{search}%')
            )

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        books = pagination.items

        return jsonify({
            'books': [book.to_dict() for book in books],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page
        }), 200

    except Exception as e:
        return jsonify({'error': '获取图书列表失败', 'details': str(e)}), 500


@books_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    try:
        book = Book.query.get_or_404(book_id)
        return jsonify({'book': book.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': '获取图书信息失败', 'details': str(e)}), 500


@books_bp.route('/', methods=['POST'])
@login_required
def add_book():
    if current_user.user_type != 'admin':
        return jsonify({'error': '仅管理员可添加图书'}), 403

    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400

        # 检查ISBN是否已存在
        if Book.query.filter_by(isbn=data.get('isbn')).first():
            return jsonify({'error': 'ISBN已存在'}), 400

        # 处理出版日期
        publish_date_str = data.get('publish_date')
        publish_date = None
        if publish_date_str:
            try:
                publish_date = datetime.strptime(publish_date_str, '%Y-%m-%d').date()
            except:
                return jsonify({'error': '出版日期格式错误，应为YYYY-MM-DD'}), 400

        book = Book(
            title=data.get('title'),
            author=data.get('author'),
            isbn=data.get('isbn'),
            publisher=data.get('publisher', ''),
            publish_date=publish_date,
            category=data.get('category', ''),
            total_copies=data.get('total_copies', 1),
            available_copies=data.get('available_copies', data.get('total_copies', 1)),
            location=data.get('location', ''),
            description=data.get('description', '')
        )

        db.session.add(book)
        db.session.commit()

        return jsonify({
            'message': '图书添加成功',
            'book': book.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '添加图书失败', 'details': str(e)}), 500


@books_bp.route('/<int:book_id>', methods=['PUT'])
@login_required
def update_book(book_id):
    if current_user.user_type != 'admin':
        return jsonify({'error': '仅管理员可修改图书'}), 403

    try:
        book = Book.query.get_or_404(book_id)
        data = request.get_json()

        # 检查ISBN是否重复
        new_isbn = data.get('isbn')
        if new_isbn and new_isbn != book.isbn:
            existing = Book.query.filter_by(isbn=new_isbn).first()
            if existing and existing.id != book_id:
                return jsonify({'error': 'ISBN已存在'}), 400

        # 更新字段
        if 'title' in data:
            book.title = data['title']
        if 'author' in data:
            book.author = data['author']
        if 'isbn' in data:
            book.isbn = data['isbn']
        if 'publisher' in data:
            book.publisher = data['publisher']
        if 'publish_date' in data:
            try:
                book.publish_date = datetime.strptime(data['publish_date'], '%Y-%m-%d').date()
            except:
                return jsonify({'error': '出版日期格式错误，应为YYYY-MM-DD'}), 400
        if 'category' in data:
            book.category = data['category']
        if 'total_copies' in data:
            book.total_copies = data['total_copies']
        if 'available_copies' in data:
            book.available_copies = data['available_copies']
        if 'location' in data:
            book.location = data['location']
        if 'description' in data:
            book.description = data['description']

        db.session.commit()

        return jsonify({
            'message': '图书更新成功',
            'book': book.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新图书失败', 'details': str(e)}), 500


@books_bp.route('/<int:book_id>', methods=['DELETE'])
@login_required
def delete_book(book_id):
    if current_user.user_type != 'admin':
        return jsonify({'error': '仅管理员可删除图书'}), 403

    try:
        book = Book.query.get_or_404(book_id)

        # 检查是否有借阅记录
        if book.borrow_records and any(r.status == 'borrowed' for r in book.borrow_records):
            return jsonify({'error': '该书有未归还的借阅记录，不能删除'}), 400

        db.session.delete(book)
        db.session.commit()

        return jsonify({'message': '图书删除成功'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除图书失败', 'details': str(e)}), 500


@books_bp.route('/stats', methods=['GET'])
def get_book_stats():
    try:
        total_books = Book.query.count()
        total_copies = db.session.query(db.func.sum(Book.total_copies)).scalar() or 0
        available_copies = db.session.query(db.func.sum(Book.available_copies)).scalar() or 0
        borrowed_copies = total_copies - available_copies

        return jsonify({
            'total_books': total_books,
            'total_copies': total_copies,
            'available_copies': available_copies,
            'borrowed_copies': borrowed_copies
        }), 200

    except Exception as e:
        return jsonify({'error': '获取统计信息失败', 'details': str(e)}), 500