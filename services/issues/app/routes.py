import math

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.dependencies import get_db
from app.schemas import (
    IssueCreate,
    IssueResponse,
    IssueStats,
    IssueUpdate,
)
from shared.auth import TokenData, get_current_user
from shared.schemas import PaginatedResponse

router = APIRouter(prefix="/api/issues", tags=["issues"])


@router.get("", response_model=PaginatedResponse[IssueResponse])
async def list_issues(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    status: str | None = Query(None),
    severity: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    items, total = await crud.list_issues(
        db, current_user.user_id, page, limit, status, severity
    )
    pages = math.ceil(total / limit) if total > 0 else 0
    return PaginatedResponse(
        data=[IssueResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        limit=limit,
        total_pages=pages,
    )


@router.get("/user/{user_id}", response_model=PaginatedResponse[IssueResponse])
async def list_issues_by_user(
    user_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    if current_user.role not in ("manager", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )
    items, total = await crud.list_issues_by_user(db, user_id, page, limit)
    pages = math.ceil(total / limit) if total > 0 else 0
    return PaginatedResponse(
        data=[IssueResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        limit=limit,
        total_pages=pages,
    )


@router.get("/stats/{user_id}", response_model=IssueStats)
async def get_issue_stats(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    stats = await crud.get_issue_stats(db, user_id)
    return IssueStats(**stats)


@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    issue = await crud.get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )
    if current_user.role not in ("manager", "admin") and issue.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )
    return IssueResponse.model_validate(issue)


@router.post("", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
async def create_issue(
    data: IssueCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    issue = await crud.create_issue(db, current_user.user_id, data)
    return IssueResponse.model_validate(issue)


@router.put("/{issue_id}", response_model=IssueResponse)
async def update_issue(
    issue_id: str,
    data: IssueUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    issue = await crud.get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )
    if issue.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can update this issue",
        )
    updated = await crud.update_issue(db, issue, data)
    return IssueResponse.model_validate(updated)


@router.delete("/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_issue(
    issue_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    issue = await crud.get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found",
        )
    if issue.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can delete this issue",
        )
    await crud.soft_delete_issue(db, issue)
