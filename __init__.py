# 导出所有蓝图
from .auth import auth_bp
from .books import books_bp
from .borrow import borrow_bp

__all__ = ['auth_bp', 'books_bp', 'borrow_bp']