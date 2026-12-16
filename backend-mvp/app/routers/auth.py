from fastapi import APIRouter, Depends

from app.security import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.get("/me")
def current_account(
    user: dict = Depends(get_current_user),
):
    metadata = user.get("user_metadata") or {}
    app_metadata = user.get("app_metadata") or {}

    return {
        "id": user.get("sub"),
        "email": user.get("email"),
        "role": app_metadata.get(
            "role",
            user.get("role", "authenticated"),
        ),
        "user_metadata": {
            "full_name": metadata.get("full_name"),
            "avatar_url": metadata.get("avatar_url"),
        },
        "email_verified": bool(
            user.get("email_verified", False)
        ),
    }