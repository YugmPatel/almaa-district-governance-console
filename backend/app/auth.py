from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from .database import get_db
from .models import StaffRole, User


def get_current_user_from_header(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_role_type: str | None = Header(default=None, alias="X-Role-Type"),
    db: Session = Depends(get_db),
) -> User:
    if not x_user_id or not x_role_type:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id and X-Role-Type headers are required for this prototype.",
        )
    roles_loader = selectinload(
        User.roles.and_(StaffRole.role_type == x_role_type)
    )
    user = db.query(User).options(roles_loader).filter(User.id == x_user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Unknown mock user.")
    if not user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The selected role context is not assigned to this user.",
        )
    return user
