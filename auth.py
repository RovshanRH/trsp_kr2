from fastapi import APIRouter, HTTPException, Response, Cookie
from itsdangerous import Signer, BadSignature
from models import LoginRequest
import uuid
import time

router = APIRouter()

SECRET_KEY = "secret_key"
signer = Signer(SECRET_KEY)

sessions = {}

USER = {
    "username": "user123",
    "password": "password123"
}

SESSION_DURATION = 300
EXTEND_THRESHOLD = 180


def create_token(user_id: str, timestamp: int):
    raw = f"{user_id}.{timestamp}"
    return signer.sign(raw.encode()).decode()


def parse_token(token: str):
    value = signer.unsign(token.encode()).decode()
    user_id, timestamp = value.split(".")
    return user_id, int(timestamp)


def validate_token_or_401(token: str | None, response: Response):
    if not token:
        response.status_code = 401
        return None, None, "Unauthorized"

    try:
        user_id, timestamp = parse_token(token)
    except (BadSignature, ValueError):
        response.status_code = 401
        return None, None, "Invalid session"

    now = int(time.time())
    elapsed = now - timestamp

    if elapsed > SESSION_DURATION or elapsed < 0:
        response.status_code = 401
        return None, None, "Session expired"

    return user_id, elapsed, None

@router.post("/login", response_model=dict)
def login(data: LoginRequest, response: Response):
    if data.username != USER["username"] or data.password != USER["password"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())
    now = int(time.time())
    token = create_token(user_id, now)

    sessions[user_id] = USER["username"]

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,
        max_age=SESSION_DURATION
    )

    return {
        "message": "Logged in",
        "session_token": token,
        "user_id": user_id
    }


@router.get("/user", response_model=dict)
def user(response: Response, session_token: str | None = Cookie(default=None)):
    user_id, _, error = validate_token_or_401(session_token, response)
    if error:
        return {"message": "Unauthorized"}

    username = sessions.get(user_id)
    if not username:
        response.status_code = 401
        return {"message": "Unauthorized"}

    return {"username": username, "user_id": user_id}


@router.get("/profile")
def profile_session(response: Response, session_token: str | None = Cookie(default=None)):
    user_id, diff, error = validate_token_or_401(session_token, response)
    if error:
        return {"message": error}
    if user_id is None:
        response.status_code = 401
        return {"message": "Invalid session"}

    username = sessions.get(user_id)
    if not username:
        response.status_code = 401
        return {"message": "Invalid session"}

    if diff is not None and EXTEND_THRESHOLD <= diff < SESSION_DURATION:
        now = int(time.time())
        new_token = create_token(user_id, now)
        response.set_cookie(
            "session_token",
            new_token,
            httponly=True,
            secure=False,
            max_age=SESSION_DURATION
        )

    return {
        "username": username,
        "user_id": user_id
    }
