# import aPI router for health check

from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check()-> dict[str, str]:
        return {"status": "ok"}