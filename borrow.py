# routes/borrow.py
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models.borrow_record import BorrowRecord
from models.book import Book
from models.user import User
from datetime import datetime

borrow_bp = Blueprint('borrow', __name__)


@borrow_bp.route('/borrow', methods=['POST'])
@login_required
def borrow_book():
    try:
        data = request.get_json()
        book_id = data.get('book_id')

        if not book_id:
            return jsonify({'error': '请提供图书ID'}), 400

        book = Book.query.get_or_404(book_id)

        # 检查是否有可借副本
        if book.available_copies <= 0:
            return jsonify({'error': '该书暂无库存'}), 400

        # 检查用户是否有未归还的同一本书
        existing_borrow = BorrowRecord.query.filter_by(
            user_id=current_user.id,
            book_id=book_id,
            status='borrowed'
        ).first()

        if existing_borrow:
            return jsonify({'error': '您已借阅该书且未归还'}), 400

        # 创建借阅记录
        borrow_record = BorrowRecord(
            user_id=current_user.id,
            book_id=book_id
        )

        # 更新图书库存
        book.available_copies -= 1

        db.session.add(borrow_record)
        db.session.commit()

        return jsonify({
            'message': '借阅成功',
            'record': borrow_record.to_dict(),
            'book': book.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '借阅失败', 'details': str(e)}), 500


@borrow_bp.route('/return/<int:record_id>', methods=['POST'])
@login_required
def return_book(record_id):
    try:
        record = BorrowRecord.query.get_or_404(record_id)

        # 检查权限
        if record.user_id != current_user.id and current_user.user_type != 'admin':
            return jsonify({'error': '无权限操作此记录'}), 403

        # 检查是否已归还
        if record.status == 'returned':
            return jsonify({'error': '该书已归还'}), 400

        # 更新记录
        record.return_date = datetime.utcnow()
        record.status = 'returned'

        # 更新图书库存
        book = Book.query.get(record.book_id)
        book.available_copies += 1

        db.session.commit()

        return jsonify({
            'message': '归还成功',
            'record': record.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '归还失败', 'details': str(e)}), 500


@borrow_bp.route('/records', methods=['GET'])
@login_required
def get_borrow_records():
    try:
        # 检查用户权限
        user_id = request.args.get('user_id', type=int)

        if user_id and current_user.user_type == 'admin':
            # 管理员可以查看指定用户的记录
            target_user = User.query.get(user_id)
            if not target_user:
                return jsonify({'error': '用户不存在'}), 404
            records = BorrowRecord.query.filter_by(user_id=user_id).all()
        else:
            # 普通用户只能查看自己的记录
            records = BorrowRecord.query.filter_by(user_id=current_user.id).all()

        return jsonify({
            'records': [record.to_dict() for record in records],
            'count': len(records)
        }), 200

    except Exception as e:
        return jsonify({'error': '获取借阅记录失败', 'details': str(e)}), 500


@borrow_bp.route('/records/<int:record_id>', methods=['GET'])
@login_required
def get_borrow_record(record_id):
    try:
        record = BorrowRecord.query.get_or_404(record_id)

        # 检查权限
        if record.user_id != current_user.id and current_user.user_type != 'admin':
            return jsonify({'error': '无权限查看此记录'}), 403

        return jsonify({'record': record.to_dict()}), 200

    except Exception as e:
        return jsonify({'error': '获取借阅记录失败', 'details': str(e)}), 500


@borrow_bp.route('/overdue', methods=['GET'])
@login_required
def get_overdue_records():
    if current_user.user_type != 'admin':
        return jsonify({'error': '仅管理员可查看逾期记录'}), 403

    try:
        overdue_records = BorrowRecord.query.filter(
            BorrowRecord.status == 'borrowed',
            BorrowRecord.due_date < datetime.utcnow()
        ).all()

        return jsonify({
            'records': [record.to_dict() for record in overdue_records],
            'count': len(overdue_records)
        }), 200

    except Exception as e:
        return jsonify({'error': '获取逾期记录失败', 'details': str(e)}), 500


@borrow_bp.route('/stats', methods=['GET'])
@login_required
def get_borrow_stats():
    if current_user.user_type != 'admin':
        return jsonify({'error': '仅管理员可查看统计信息'}), 403

    try:
        total_records = BorrowRecord.query.count()
        borrowed_records = BorrowRecord.query.filter_by(status='borrowed').count()
        returned_records = BorrowRecord.query.filter_by(status='returned').count()
        overdue_records = BorrowRecord.query.filter(
            BorrowRecord.status == 'borrowed',
            BorrowRecord.due_date < datetime.utcnow()
        ).count()

        return jsonify({
            'total_records': total_records,
            'borrowed_records': borrowed_records,
            'returned_records': returned_records,
            'overdue_records': overdue_records
        }), 200

    except Exception as e:
        return jsonify({'error': '获取统计信息失败', 'details': str(e)}), 500