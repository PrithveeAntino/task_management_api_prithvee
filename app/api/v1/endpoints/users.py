from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api import deps
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserOut, UserUpdate

router = APIRouter()

@router.get("/", response_model=List[UserOut])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.patch("/{id}/role", response_model=UserOut)
def update_user_role(
    *,
    db: Session = Depends(get_db),
    id: int,
    role: UserRole,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.role = role.value
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.delete("/{id}", response_model=UserOut)
def delete_user(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Admins cannot delete themselves")
    
    db.delete(user)
    db.commit()
    return user
