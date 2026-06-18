from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_session
from app.db.base import Base
from app.main import app
from app.models.locus import Locus, LocusMember


@pytest.fixture()
def engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def attach_schema(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("ATTACH DATABASE ':memory:' AS rnacen")
        cursor.close()

    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture()
def session(engine: Engine) -> Generator[Session, None, None]:
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with session_factory() as session:
        seed_data(session)
        yield session


@pytest.fixture()
def client(session: Session) -> Generator[TestClient, None, None]:
    def override_session() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def auth_header(client: TestClient, username: str, password: str | None = None) -> dict[str, str]:
    response = client.post(
        "/auth/token",
        json={"username": username, "password": password or username},
    )
    assert response.status_code == 200
    token = response.json()["accessToken"]
    return {"Authorization": f"Bearer {token}"}


def seed_data(session: Session) -> None:
    session.add_all(
        [
            Locus(
                id=155095,
                assembly_id="ASM465v1",
                locus_name="locus-a",
                public_locus_name="PUBLIC_A",
                chromosome="1",
                strand="1",
                locus_start=100,
                locus_stop=150,
                member_count=2,
            ),
            Locus(
                id=155107,
                assembly_id="PhumU2",
                locus_name="locus-b",
                public_locus_name="PUBLIC_B",
                chromosome="2",
                strand="-1",
                locus_start=200,
                locus_stop=300,
                member_count=1,
            ),
            LocusMember(
                id=1,
                urs_taxid="URS_ALLOWED",
                region_id=86118093,
                locus_id=155095,
                membership_status="member",
            ),
            LocusMember(
                id=2,
                urs_taxid="URS_OTHER",
                region_id=41412159,
                locus_id=155107,
                membership_status="highlighted",
            ),
        ]
    )
    session.commit()
