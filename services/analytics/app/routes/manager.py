from fastapi import APIRouter, Depends

from ..clients import get_all_stats, get_user_by_id, get_users
from ..dependencies import (
    CurrentUser,
    build_forwarding_headers,
    get_current_user,
    require_manager_or_admin,
)
from ..schemas import DashboardSummary, RecruitDashboardResponse, RecruitListResponse

router = APIRouter(prefix="/api/manager", tags=["manager"])


@router.get("/recruits", response_model=RecruitListResponse)
async def list_recruits(
    current_user: CurrentUser = Depends(get_current_user),
) -> RecruitListResponse:
    require_manager_or_admin(current_user)
    headers = build_forwarding_headers(current_user)
    recruits = await get_users(headers, role="recruit", is_active=True, limit=100)
    return RecruitListResponse(data=recruits)


@router.get("/recruits/{recruit_id}/dashboard", response_model=RecruitDashboardResponse)
async def recruit_dashboard(
    recruit_id: str,
    current_user: CurrentUser = Depends(get_current_user),
) -> RecruitDashboardResponse:
    require_manager_or_admin(current_user)
    headers = build_forwarding_headers(current_user)

    user_info = await get_user_by_id(recruit_id, headers)
    stats = await get_all_stats(recruit_id)

    return RecruitDashboardResponse(
        data={
            "user": user_info or {},
            "summary": DashboardSummary(**stats).model_dump(),
        }
    )
