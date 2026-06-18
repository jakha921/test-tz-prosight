from sqlalchemy import BigInteger, Integer, Text
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship

from app.db.base import Base

DB_SCHEMA = "rnacen"


class LocusMember(Base):
    __tablename__ = "rnc_locus_members"
    __table_args__ = {"schema": DB_SCHEMA}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    urs_taxid: Mapped[str] = mapped_column(Text, nullable=False)
    region_id: Mapped[int] = mapped_column(Integer, nullable=False)
    locus_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    membership_status: Mapped[str] = mapped_column(Text, nullable=False)


class Locus(Base):
    __tablename__ = "rnc_locus"
    __table_args__ = {"schema": DB_SCHEMA}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    assembly_id: Mapped[str] = mapped_column(Text, nullable=False)
    locus_name: Mapped[str] = mapped_column(Text, nullable=False)
    public_locus_name: Mapped[str] = mapped_column(Text, nullable=False)
    chromosome: Mapped[str] = mapped_column(Text, nullable=False)
    strand: Mapped[str] = mapped_column(Text, nullable=False)
    locus_start: Mapped[int] = mapped_column(Integer, nullable=False)
    locus_stop: Mapped[int] = mapped_column(Integer, nullable=False)
    member_count: Mapped[int] = mapped_column(Integer, nullable=False)

    members: Mapped[list[LocusMember]] = relationship(
        "LocusMember",
        primaryjoin=lambda: Locus.id == foreign(LocusMember.locus_id),
        viewonly=True,
        lazy="selectin",
    )
