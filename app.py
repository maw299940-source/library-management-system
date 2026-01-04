import os
import sys

# 设置Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

print(f"📁 项目根目录: {current_dir}")
print(f"🐍 Python版本: {sys.version[:20]}")

from flask import Flask, render_template, jsonify
from datetime import datetime


def create_app():
    """应用工厂函数"""
    app = Flask(__name__)

    # 配置
    app.config['SECRET_KEY'] = 'dev-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:12345678@localhost/library_system'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = True

    # 从 extensions 导入
    from extensions import db, bcrypt, login_manager, cors

    # 初始化扩展
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    cors.init_app(app)

    # 配置登录管理器
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录'
    login_manager.login_message_category = 'info'

    # 延迟导入模型和蓝图
    with app.app_context():
        # 导入模型
        from models.user import User
        from models.book import Book
        from models.borrow_record import BorrowRecord

        # 添加 user_loader
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        # 创建数据库表
        try:
            db.create_all()
            print("✅ 数据库表创建完成！")
        except Exception as e:
            print(f"⚠️ 数据库表创建失败: {e}")
            import traceback
            traceback.print_exc()

        # 注册蓝图
        try:
            from routes.auth import auth_bp
            from routes.books import books_bp
            from routes.borrow import borrow_bp

            app.register_blueprint(auth_bp, url_prefix='/auth')
            app.register_blueprint(books_bp, url_prefix='/books')
            app.register_blueprint(borrow_bp, url_prefix='/borrow')
            print("✅ 蓝图注册成功")
        except Exception as e:
            print(f"❌ 蓝图注册失败: {e}")
            import traceback
            traceback.print_exc()

    # 主页路由
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/api/status')
    def status():
        return jsonify({
            'status': 'running',
            'message': '图书馆管理系统已启动',
            'database': 'MySQL library_system'
        })

    # 错误处理
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': '未找到页面', 'message': str(e)}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'error': '服务器内部错误', 'message': str(e)}), 500

    return app


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 正在启动图书馆管理系统...")
    print("=" * 60)

    app = create_app()

    print("\n🎉 应用启动成功！")
    print("🌐 访问地址: http://localhost:5000")
    print("📚 功能菜单:")
    print("  • 主页: http://localhost:5000/")
    print("  • 图书列表: http://localhost:5000/books")
    print("  • 用户登录: http://localhost:5000/auth/login")
    print("  • 用户注册: http://localhost:5000/auth/register")
    print("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=5000)