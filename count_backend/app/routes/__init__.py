from fastapi import APIRouter
from .user_routes import router as user_router
from .image_routes import router as image_router
from .ml_routes import router as ml_router

api_router = APIRouter()
api_router.include_router(user_router)
api_router.include_router(image_router)
api_router.include_router(ml_router)
