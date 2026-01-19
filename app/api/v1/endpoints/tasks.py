from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.api import deps
from app.db.session import get_db
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskStats

router = APIRouter()

@router.post("/", response_model=TaskOut)
def create_task(
    *,
    db: Session = Depends(get_db),
    task_in: TaskCreate,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    db_obj = Task(
        **task_in.model_dump(),
        created_by=current_user.id
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@router.get("/", response_model=List[TaskOut])
def read_tasks(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    search: Optional[str] = None,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    query = db.query(Task)
    
    # Authorization: Users see own tasks (or assigned to them), Admin sees all
    if current_user.role != "admin":
        query = query.filter(or_(Task.created_by == current_user.id, Task.assignee_id == current_user.id))
    
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if search:
        query = query.filter(
            or_(
                Task.title.contains(search),
                Task.description.contains(search)
            )
        )
    
    return query.offset(skip).limit(limit).all()

@router.get("/stats", response_model=TaskStats)
def get_task_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    query = db.query(Task)
    if current_user.role != "admin":
        query = query.filter(or_(Task.created_by == current_user.id, Task.assignee_id == current_user.id))
    
    total = query.count()
    completed = query.filter(Task.status == TaskStatus.COMPLETED).count()
    pending = query.filter(Task.status == TaskStatus.PENDING).count()
    
    # Priority counts
    priority_stats = db.query(Task.priority, func.count(Task.id)).group_by(Task.priority)
    if current_user.role != "admin":
        priority_stats = priority_stats.filter(or_(Task.created_by == current_user.id, Task.assignee_id == current_user.id))
    
    priority_dict = {p.name: count for p, count in priority_stats.all()}
    
    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "tasks_by_priority": priority_dict
    }

@router.get("/{id}", response_model=TaskOut)
def read_task(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    task = db.query(Task).filter(Task.id == id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if current_user.role != "admin" and task.created_by != current_user.id and task.assignee_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return task

@router.put("/{id}", response_model=TaskOut)
def update_task(
    *,
    db: Session = Depends(get_db),
    id: int,
    task_in: TaskUpdate,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    task = db.query(Task).filter(Task.id == id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Permission Logic:
    # Admin/Creator: update all fields
    # Assignee: update status only
    is_admin = current_user.role == "admin"
    is_creator = task.created_by == current_user.id
    is_assignee = task.assignee_id == current_user.id

    if not (is_admin or is_creator or is_assignee):
        raise HTTPException(status_code=403, detail="Not enough permissions")

    update_data = task_in.model_dump(exclude_unset=True)
    
    if is_assignee and not (is_admin or is_creator):
        # Restriction: Assignee can ONLY update status
        allowed_fields = {"status"}
        update_data = {k: v for k, v in update_data.items() if k in allowed_fields}
        if not update_data:
             raise HTTPException(status_code=403, detail="Assignees can only update task status")

    for field in update_data:
        setattr(task, field, update_data[field])

    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@router.delete("/{id}", response_model=TaskOut)
def delete_task(
    *,
    db: Session = Depends(get_db),
    id: int,
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    task = db.query(Task).filter(Task.id == id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if current_user.role != "admin" and task.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only creator or admin can delete task")
    
    db.delete(task)
    db.commit()
    return task
