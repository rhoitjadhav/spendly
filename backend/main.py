import sys

import uvicorn
from common.exceptions import AppError
from config import CORS_ORIGINS
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


def run_app() -> FastAPI:
    from app.analytics.routes import router as analytics_router
    from app.documents.routes import router as documents_router
    from app.lendings.routes import router as lendings_router
    from app.transactions.routes import router as transactions_router

    app = FastAPI(title="Spendly", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": {"detail": str(exc), "code": exc.code}},
        )

    app.include_router(documents_router)
    app.include_router(transactions_router)
    app.include_router(analytics_router)
    app.include_router(lendings_router)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    return app


def run_ai() -> FastAPI:
    from ai.routers import router as ai_router

    app = FastAPI(title="Agents", version="1.0.0")

    app.include_router(ai_router)

    return app


app = run_app()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ai":
        _app = run_ai()
        port = 8100
    else:
        _app = app
        port = 8200

    uvicorn.run(_app, host="0.0.0.0", port=port)
