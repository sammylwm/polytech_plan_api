from contextlib import asynccontextmanager

import uvicorn
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI, Request
from redis.asyncio import Redis

from admin import setup_admin
from core.models import db_helper
from routers import router
from routers.auth.page import router as login_page_router
from scheduler import get_reminders
from settings.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = Redis(
        host=settings.core.redis.host,
        port=settings.core.redis.port,
        db=0,
        password=settings.core.redis.password.get_secret_value(),
        decode_responses=True,
        socket_timeout=5,
    )
    await redis.ping()
    app.state.redis = redis
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(
        get_reminders,
        CronTrigger(second=0),
        args=[redis],
        id="reminders",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=30,
    )
    scheduler.start()
    app.state.scheduler = scheduler
    # start
    yield
    # stop
    await redis.aclose()
    await db_helper.dispose()
    scheduler.shutdown(wait=False)


app = FastAPI(debug=settings.app.debug, lifespan=lifespan)


@app.get("/debug/jons")
async def get_jobs(request: Request):
    return [
        {
            "id": job.id,
            "name": job.name,
            "trigger": str(job.trigger),
            "next_run_time": job.next_run_time,
        }
        for job in request.app.state.scheduler.get_jobs()
    ]


app.include_router(router, prefix="/api")
app.include_router(login_page_router)

if settings.app.debug:
    setup_admin(app)


if __name__ == "__main__":
    print(settings.model_dump_json(indent=2))
    uvicorn.run("main:app", host=settings.app.host, port=settings.app.port, reload=True)
