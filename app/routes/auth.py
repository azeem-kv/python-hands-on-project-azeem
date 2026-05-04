"""Authentication routes for user registration and login."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserOut, Token
from app.services import user_service
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=201,
    summary="Register a new user",
    description="Create a new user account with email, name, and password. "
    "Returns the created user profile (password is never returned). "
    "Fails with 400 if the email is already registered.",
)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, user_data)


@router.post(
    "/login",
    response_model=Token,
    summary="Login and get JWT token",
    description="Authenticate with email and password. "
    "Returns a JWT access token valid for the configured expiration time. "
    "Fails with 401 for invalid credentials.",
)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    return user_service.authenticate_user(db, login_data)


@router.get(
    "/me",
    response_model=UserOut,
    summary="Get current user profile",
    description="Returns the profile of the authenticated user. "
    "Requires a valid JWT token in the Authorization header.",
)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
