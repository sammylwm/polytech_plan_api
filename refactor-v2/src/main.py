import uvicorn
from fastapi import FastAPI

from auth.view import router
from settings.config import settings

app = FastAPI(debug=settings.app.debug)
app.include_router(router)


@app.get("/hello")
def hello():
    return {"message": "hello"}


if __name__ == "__main__":
    print(settings.model_dump_json(indent=2))
    uvicorn.run("main:app", host=settings.app.host, port=settings.app.port, reload=True)
