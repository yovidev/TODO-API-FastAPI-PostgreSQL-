from typing import Annotated, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.api.deps import get_current_user
from app.db.session import get_session
from app.models.task import Task, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut

router = APIRouter()

@router.post("", response_model=TaskOut, status_code=201)
async def create_task(
    payload: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    status_value = TaskStatus(payload.status) if payload.status else TaskStatus.pending
    task = Task(
        title=payload.title,
        description=payload.description,
        status=status_value,
        user_id=current_user.id,
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return TaskOut(
        id=task.id, title=task.title, description=task.description,
        status=task.status.value, created_at=task.created_at, user_id=task.user_id
    )

@router.get("", response_model=list[TaskOut])
async def list_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    status_filter: Optional[TaskStatus] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    stmt = select(Task).where(Task.user_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Task.status == status_filter)
    if search:
        like = f"%{search.lower()}%"
        stmt = stmt.where(Task.title.ilike(like))
    stmt = stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset)
    result = await session.execute(stmt)
    tasks = result.scalars().all()
    return [
        TaskOut(
            id=t.id, title=t.title, description=t.description,
            status=t.status.value, created_at=t.created_at, user_id=t.user_id
        )
        for t in tasks
    ]

@router.get("/{task_id}", response_model=TaskOut)
async def get_task(
    task_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    result = await session.execute(
        select(Task).where(and_(Task.id == task_id, Task.user_id == current_user.id))
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada.")
    return TaskOut(
        id=task.id, title=task.title, description=task.description,
        status=task.status.value, created_at=task.created_at, user_id=task.user_id
    )

@router.put("/{task_id}", response_model=TaskOut)
async def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    result = await session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada.")
    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.status is not None:
        task.status = TaskStatus(payload.status)
    await session.commit()
    await session.refresh(task)
    return TaskOut(
        id=task.id, title=task.title, description=task.description,
        status=task.status.value, created_at=task.created_at, user_id=task.user_id
    )

@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    result = await session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    )
    task = result.scalar_one_or_none()
    if not task:
        return  # idempotente
    await session.delete(task)
    await session.commit()
    return
