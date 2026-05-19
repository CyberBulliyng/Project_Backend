#app/core/dependencies.py
from fastapi import Depends, HTTPException, status
from jose import jwt
from app.core.config import settings
from app.models.user import UserRole

def get_current_user(token: str = Depends(oauth2_scheme), db=Depends(get_db)):
    user = user_repo.get_by_email(db, payload.sub)
    return user

def require_role(required_role: UserRole):
    def dep(user = Depends(get_current_user)):
        if user.role != required_role and user.role != UserRole.ADMIN:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        return user
    return dep