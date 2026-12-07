from fastapi import APIRouter

router = APIRouter(tags=["Auth"])


@router.get("/test/")
def test():
    return {"message": "test"}
