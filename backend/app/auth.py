from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from .database import get_db
from .models import User


def get_current_user_from_header(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    db: Session = Depends(get_db),
) -> User:
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required for this prototype.",
        )
    user = (
        db.query(User)
        .options(selectinload(User.roles))
        .filter(User.id == x_user_id)
        .first()
    )
    if not user:
        raise HTTPException(status_code=401, detail="Unknown mock user.")
    return user

