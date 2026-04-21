from jose import JWTError, jwt
from pydantic import BaseModel


class TokenData(BaseModel):
    user_id: str
    email: str
    role: str


def decode_token(token: str, secret: str, algorithms: list[str] | None = None) -> TokenData:
    """Decode a JWT token and return TokenData."""
    if algorithms is None:
        algorithms = ["HS256"]
    try:
        payload = jwt.decode(token, secret, algorithms=algorithms)
        return TokenData(
            user_id=payload.get("sub", ""),
            email=payload.get("email", ""),
            role=payload.get("role", ""),
        )
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")
