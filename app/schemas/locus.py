from enum import StrEnum

from pydantic import BaseModel

from app.models.locus import Locus, LocusMember


class MembershipStatus(StrEnum):
    member = "member"
    highlighted = "highlighted"


class Sideload(StrEnum):
    locus_members = "locusMembers"


class SortField(StrEnum):
    id = "id"
    assembly_id = "assemblyId"
    locus_start = "locusStart"
    locus_stop = "locusStop"
    member_count = "memberCount"


class SortOrder(StrEnum):
    asc = "asc"
    desc = "desc"


class LocusMemberResponse(BaseModel):
    id: int
    ursTaxid: str
    regionId: int
    locusId: int
    membershipStatus: str


class LocusResponse(BaseModel):
    id: int
    assemblyId: str
    locusName: str
    publicLocusName: str
    chromosome: str
    strand: str
    locusStart: int
    locusStop: int
    memberCount: int
    locusMembers: list[LocusMemberResponse] | None = None


def member_to_response(member: LocusMember) -> LocusMemberResponse:
    return LocusMemberResponse(
        id=member.id,
        ursTaxid=member.urs_taxid,
        regionId=member.region_id,
        locusId=member.locus_id,
        membershipStatus=member.membership_status,
    )


def locus_to_response(locus: Locus, *, include_members: bool) -> LocusResponse:
    return LocusResponse(
        id=locus.id,
        assemblyId=locus.assembly_id,
        locusName=locus.locus_name,
        publicLocusName=locus.public_locus_name,
        chromosome=locus.chromosome,
        strand=locus.strand,
        locusStart=locus.locus_start,
        locusStop=locus.locus_stop,
        memberCount=locus.member_count,
        locusMembers=[member_to_response(member) for member in locus.members]
        if include_members
        else None,
    )
