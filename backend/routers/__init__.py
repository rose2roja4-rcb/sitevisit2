from routers.auth import router as auth_router
from routers.users import router as users_router
from routers.organizations import router as organizations_router
from routers.advance_requests import router as advance_requests_router
from routers.final_claims import router as final_claims_router
from routers.photos import router as photos_router
from routers.ai import router as ai_router
from routers.dashboard import router as dashboard_router

__all__ = [
    'auth_router',
    'users_router', 
    'organizations_router',
    'advance_requests_router',
    'final_claims_router',
    'photos_router',
    'ai_router',
    'dashboard_router'
]
