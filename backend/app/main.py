from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.trustedhost import TrustedHostMiddleware
from app.config import Settings
from app.database import make_engine
from app.content import library
from app.routes import care, conditions, health, my_data, patients, plans

def create_app(settings: Settings | None = None):
    config = settings or Settings()
    library()  # fail at startup, not per request, if stored content fails its safety checks
    engine = make_engine(config.database_url)
    @asynccontextmanager
    async def lifespan(app):
        yield
        engine.dispose()
    app = FastAPI(title="Recovery Companion API", version="0.1.0", lifespan=lifespan)
    app.state.settings = config
    app.state.engine = engine
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=config.allowed_hosts)
    @app.middleware("http")
    async def privacy_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
    @app.exception_handler(SQLAlchemyError)
    async def database_error(request, error):
        return JSONResponse(status_code=503, content={"detail": "Database unavailable. Please retry later."})
    app.include_router(health.router)
    app.include_router(patients.router)
    for router in (care.diagnoses, care.medications, care.instructions, care.context, conditions.router, plans.router, my_data.router):
        app.include_router(router)
    return app
