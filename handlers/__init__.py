from .registration import router as reg_router
from .analyzer import router as ana_router
from .workout import router as work_router

all_handlers_routers = [reg_router, ana_router, work_router]