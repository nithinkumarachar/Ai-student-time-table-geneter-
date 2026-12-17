from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.password_reset import PasswordResetToken
from app.schemas.password_reset import (
    ForgotPasswordRequest,
    ResetPasswordRequest
)
from app.services.password_reset import (
    generate_reset_token,
    hash_reset_token
)
from app.auth.security import hash_password

router = APIRouter(
    prefix="/password",
    tags=["Password Recovery"]
)


@router.post("/forgot")
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user:
        return {
            "message": "If the account exists, reset instructions will be sent."
        }

    token, token_hash, expires_at = generate_reset_token()

    reset_record = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    db.add(reset_record)
    db.commit()

    # Development testing only. Replace with email delivery before production.
    return {
        "message": "Password reset requested.",
        "development_reset_token": token
    }


@router.post("/reset")
def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    token_hash = hash_reset_token(data.token)

    record = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.is_used == False
    ).first()

    if not record:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already used reset token"
        )

    now = datetime.now(timezone.utc)
    expiry = record.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= now:
        raise HTTPException(
            status_code=400,
            detail="Reset token has expired"
        )

    user = db.query(User).filter(
        User.id == record.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=400,
            detail="User account not found"
        )

    user.hashed_password = hash_password(data.new_password)
    record.is_used = True

    db.commit()

    return {"message": "Password reset successful."}
