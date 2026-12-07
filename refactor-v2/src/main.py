import uvicorn
from fastapi import FastAPI

from settings.config import settings

app = FastAPI(debug=settings.app.debug)


@app.get("/hello")
def hello():
    return {"message": "hello"}


if __name__ == "__main__":
    print(settings.model_dump_json(indent=2))
    uvicorn.run("main:app", host=settings.app.host, port=settings.app.port, reload=True)
