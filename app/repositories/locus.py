from sqlalchemy import Select, asc, desc, select
from sqlalchemy.orm import Session, selectinload, with_loader_criteria

from app.models.locus import Locus, LocusMember
from app.schemas.locus import MembershipStatus, SortField, SortOrder

LIMITED_REGION_IDS = (86118093, 86696489, 88186467)

SORT_COLUMNS = {
    SortField.id: Locus.id,
    SortField.assembly_id: Locus.assembly_id,
    SortField.locus_start: Locus.locus_start,
    SortField.locus_stop: Locus.locus_stop,
    SortField.member_count: Locus.member_count,
}


class LocusRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_loci(
        self,
        *,
        id_values: list[int] | None,
        assembly_id: str | None,
        region_ids: list[int] | None,
        membership_status: MembershipStatus | None,
        include_members: bool,
        limit: int,
        offset: int,
        sort_by: SortField,
        sort_order: SortOrder,
    ) -> list[Locus]:
        stmt = select(Locus)

        if id_values:
            stmt = stmt.where(Locus.id.in_(id_values))
        if assembly_id:
            stmt = stmt.where(Locus.assembly_id == assembly_id)

        stmt = self._apply_member_filters(stmt, region_ids, membership_status)

        if include_members:
            stmt = stmt.options(selectinload(Locus.members))
            if region_ids:
                stmt = stmt.options(
                    with_loader_criteria(
                        LocusMember,
                        LocusMember.region_id.in_(region_ids),
                        include_aliases=True,
                    )
                )
            if membership_status:
                stmt = stmt.options(
                    with_loader_criteria(
                        LocusMember,
                        LocusMember.membership_status == membership_status.value,
                        include_aliases=True,
                    )
                )

        sort_column = SORT_COLUMNS[sort_by]
        direction = desc if sort_order == SortOrder.desc else asc
        stmt = stmt.order_by(direction(sort_column)).limit(limit).offset(offset)

        return list(self.session.scalars(stmt).unique().all())

    def _apply_member_filters(
        self,
        stmt: Select[tuple[Locus]],
        region_ids: list[int] | None,
        membership_status: MembershipStatus | None,
    ) -> Select[tuple[Locus]]:
        if not region_ids and not membership_status:
            return stmt

        stmt = stmt.join(Locus.members).distinct()
        if region_ids:
            stmt = stmt.where(LocusMember.region_id.in_(region_ids))
        if membership_status:
            stmt = stmt.where(LocusMember.membership_status == membership_status.value)
        return stmt
