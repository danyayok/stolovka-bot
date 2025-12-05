from .common import router as common_router
from .employee import router as employee_router
from .chef import router as chef_router
from .admin import router as admin_router

__all__ = ['common_router', 'employee_router', 'chef_router', 'admin_router']