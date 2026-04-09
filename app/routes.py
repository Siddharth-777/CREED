from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.db import get_db

router = APIRouter()


# ── Auth ──────────────────────────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=schemas.UserOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Auth"],
    summary="Register a new user",
)
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    """Create a new user account. Email must be unique."""
    if db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        name=payload.name,
        email=payload.email,
        password=hash_password(payload.password),
        role=payload.role or "student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post(
    "/login",
    response_model=schemas.TokenResponse,
    tags=["Auth"],
    summary="Login with email & password (JSON)",
)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate with JSON body and receive a JWT access token.

    Use the returned `access_token` as a **Bearer token** in the Authorize dialog.
    """
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.post(
    "/token",
    response_model=schemas.TokenResponse,
    tags=["Auth"],
    summary="Login (OAuth2 form — used by Swagger Authorize button)",
    description="Accepts `username` (your email) and `password` as form fields. "
                "This endpoint powers the **Authorize** button in Swagger UI.",
)
def token_login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    OAuth2-compatible login used by the Swagger UI Authorize button.
    - **username**: your email address
    - **password**: your password
    """
    user = db.query(models.User).filter(models.User.email == form.username).first()
    if not user or not verify_password(form.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


# ── Profile ───────────────────────────────────────────────────────────────────

@router.post(
    "/profile",
    response_model=schemas.ProfileOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Profile"],
    summary="Create your profile",
)
def create_profile(
    payload: schemas.ProfileCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Create a profile for the authenticated user. Each user can have only one profile."""
    if db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first():
        raise HTTPException(status_code=400, detail="Profile already exists")

    profile = models.Profile(user_id=current_user.id, **payload.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get(
    "/profile/me",
    response_model=schemas.ProfileOut,
    tags=["Profile"],
    summary="Get your profile",
)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Fetch the profile of the currently authenticated user."""
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Create one via POST /profile.")
    return profile


# ── Skills ────────────────────────────────────────────────────────────────────

@router.post(
    "/skills",
    response_model=schemas.UserSkillOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Skills"],
    summary="Add a skill",
)
def add_skill(
    payload: schemas.UserSkillCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Add a skill to the authenticated user's profile. Duplicate skill names are rejected."""
    existing = (
        db.query(models.UserSkill)
        .filter(
            models.UserSkill.user_id == current_user.id,
            models.UserSkill.skill_name == payload.skill_name,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail=f"Skill '{payload.skill_name}' already added")

    skill = models.UserSkill(user_id=current_user.id, **payload.model_dump())
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return skill


@router.get(
    "/skills",
    response_model=list[schemas.UserSkillOut],
    tags=["Skills"],
    summary="List your skills",
)
def get_skills(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Return all skills added by the authenticated user."""
    return db.query(models.UserSkill).filter(models.UserSkill.user_id == current_user.id).all()
