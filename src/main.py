from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from redis.asyncio import Redis

from admin import setup_admin
from core.models import db_helper
from routers import router
from routers.auth.page import router as login_page_router
from settings.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = Redis(
        host="redis",
        port=6379,
        db=0,
        password=settings.core.redis.password.get_secret_value(),
        decode_responses=True,
        socket_timeout=5,
    )
    await redis.ping()
    app.state.redis = redis
    # start
    yield
    # stop
    await redis.aclose()
    await db_helper.dispose()


app = FastAPI(debug=settings.app.debug, lifespan=lifespan)
app.include_router(router, prefix="/api")
app.include_router(login_page_router)

if settings.app.debug:
    setup_admin(app)


if __name__ == "__main__":
    print(settings.model_dump_json(indent=2))
    uvicorn.run("main:app", host=settings.app.host, port=settings.app.port, reload=True)
