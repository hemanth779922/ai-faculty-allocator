from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

SECRET_KEY = "ai-faculty-allocator-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


# Faculty ID : Password
FACULTY_USERS = {
    "FAC001": "12345",
    "FAC002": "12345",
    "FAC003": "12345",
}


def authenticate_faculty(faculty_id: str, password: str) -> bool:
    """Check Faculty ID and password."""

    faculty_id = faculty_id.strip().upper()

    stored_password = FACULTY_USERS.get(faculty_id)

    if stored_password is None:
        return False

    return stored_password == password


def create_access_token(faculty_id: str) -> str:
    """Create JWT token after successful login."""

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": faculty_id,
        "exp": expire
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def verify_token(token: str):
    """Verify JWT token and return Faculty ID."""

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        faculty_id = payload.get("sub")

        if not faculty_id:
            return None

        return faculty_id

    except JWTError:
        return None