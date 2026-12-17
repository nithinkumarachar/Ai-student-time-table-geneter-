from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.email_verification import EmailVerificationToken
from app.schemas.email_verification import (
    VerifyEmailRequest,
    ResendVerificationRequest
)
from app.services.email_verification import (
    generate_verification_token,
    hash_verification_token
)

router = APIRouter(
    prefix="/email",
    tags=["Email Verification"]
)


@router.post("/verify")
def verify_email(
    data: VerifyEmailRequest,
    db: Session = Depends(get_db)
):
    token_hash = hash_verification_token(data.token)

    record = db.query(EmailVerificationToken).filter(
        EmailVerificationToken.token_hash == token_hash,
        EmailVerificationToken.is_used == False
    ).first()

    if not record:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already used verification token"
        )

    expiry = record.expires_at
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Verification token has expired"
        )

    user = db.query(User).filter(
        User.id == record.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.is_verified = True
    record.is_used = True
    db.commit()

    return {"message": "Email verified successfully."}


@router.post("/resend")
def resend_verification(
    data: ResendVerificationRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user:
        return {
            "message": "If the account exists, verification instructions will be sent."
        }

    if user.is_verified:
        return {"message": "Email is already verified."}

    token, token_hash, expires_at = generate_verification_token()

    record = EmailVerificationToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    db.add(record)
    db.commit()

    # Development testing only. Replace with real email delivery.
    return {
        "message": "Verification requested.",
        "development_verification_token": token
    }
