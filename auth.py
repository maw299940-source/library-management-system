# routes/auth.py
from flask import Blueprint, request, jsonify, render_template
from flask_login import login_user, logout_user, current_user, login_required
from extensions import db
from models.user import User

auth_bp = Blueprint('auth', __name__)


# 支持 GET 和 POST 方法
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        # 返回注册页面
        return render_template('register.html')

    # POST 请求处理注册逻辑
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400

        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        phone = data.get('phone', '')
        user_type = data.get('user_type', 'student')

        # 验证必填字段
        if not username or not email or not password:
            return jsonify({'error': '用户名、邮箱和密码为必填项'}), 400

        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'error': '用户名已存在'}), 400

        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return jsonify({'error': '邮箱已被注册'}), 400

        # 创建用户
        user = User(
            username=username,
            email=email,
            phone=phone,
            user_type=user_type
        )
        user.password = password  # 自动加密密码

        db.session.add(user)
        db.session.commit()

        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '注册失败', 'details': str(e)}), 500


# 支持 GET 和 POST 方法
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        # 返回登录页面
        return render_template('login.html')

    # POST 请求处理登录逻辑
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400

        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return jsonify({'error': '用户名和密码为必填项'}), 400

        user = User.query.filter_by(username=username).first()

        if user and user.verify_password(password):
            if not user.is_active:
                return jsonify({'error': '账户已被禁用'}), 403

            login_user(user, remember=data.get('remember', False))

            return jsonify({
                'message': '登录成功',
                'user': user.to_dict(),
                'is_authenticated': True
            }), 200
        else:
            return jsonify({'error': '用户名或密码错误'}), 401

    except Exception as e:
        return jsonify({'error': '登录失败', 'details': str(e)}), 500


@auth_bp.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    if request.method == 'GET':
        from flask import redirect, url_for
        return redirect(url_for('index'))
    return jsonify({'message': '退出成功'}), 200


@auth_bp.route('/current', methods=['GET'])
def get_current_user():
    if current_user.is_authenticated:
        return jsonify({
            'user': current_user.to_dict(),
            'is_authenticated': True
        }), 200
    else:
        return jsonify({
            'user': None,
            'is_authenticated': False
        }), 200


@auth_bp.route('/users', methods=['GET'])
@login_required
def get_all_users():
    if current_user.user_type != 'admin':
        return jsonify({'error': '权限不足'}), 403

    users = User.query.all()
    return jsonify({
        'users': [user.to_dict() for user in users],
        'count': len(users)
    }), 200