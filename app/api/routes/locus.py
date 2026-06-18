from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser, DbSession
from app.core.security import UserRole
from app.repositories.locus import LIMITED_REGION_IDS, LocusRepository
from app.schemas.locus import (
    LocusResponse,
    MembershipStatus,
    Sideload,
    SortField,
    SortOrder,
    locus_to_response,
)

router = APIRouter()


@router.get("/locus", response_model=list[LocusResponse], response_model_exclude_none=True)
def list_locus(
    current_user: CurrentUser,
    session: DbSession,
    id_values: Annotated[list[int] | None, Query(alias="id")] = None,
    assembly_id: Annotated[str | None, Query(alias="assemblyId")] = None,
    region_id: Annotated[list[int] | None, Query(alias="regionId")] = None,
    membership_status: Annotated[MembershipStatus | None, Query(alias="membershipStatus")] = None,
    sideload: Annotated[Sideload | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 1000,
    offset: Annotated[int, Query(ge=0)] = 0,
    sort_by: Annotated[SortField, Query(alias="sortBy")] = SortField.id,
    sort_order: Annotated[SortOrder, Query(alias="sortOrder")] = SortOrder.asc,
) -> list[LocusResponse]:
    include_members = sideload == Sideload.locus_members

    if include_members and current_user.role == UserRole.normal:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Normal users cannot use sideloading",
        )

    effective_region_ids = region_id
    if current_user.role == UserRole.limited:
        requested = set(region_id or LIMITED_REGION_IDS)
        forbidden = requested.difference(LIMITED_REGION_IDS)
        if forbidden:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Limited user cannot access requested regionId",
            )
        effective_region_ids = sorted(requested)

    repository = LocusRepository(session)
    rows = repository.list_loci(
        id_values=id_values,
        assembly_id=assembly_id,
        region_ids=effective_region_ids,
        membership_status=membership_status,
        include_members=include_members,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return [locus_to_response(row, include_members=include_members) for row in rows]
