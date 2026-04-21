from fastapi import HTTPException


class ServiceError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str, details: dict | None = None):
        detail = {"error": {"code": code, "message": message, "details": details}}
        super().__init__(status_code=status_code, detail=detail)
