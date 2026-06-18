from fastapi.testclient import TestClient

from tests.conftest import auth_header


def test_admin_can_sideload_locus_members(client: TestClient) -> None:
    response = client.get(
        "/locus?sideload=locusMembers&id=155095",
        headers=auth_header(client, "admin"),
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 155095,
            "assemblyId": "ASM465v1",
            "locusName": "locus-a",
            "publicLocusName": "PUBLIC_A",
            "chromosome": "1",
            "strand": "1",
            "locusStart": 100,
            "locusStop": 150,
            "memberCount": 2,
            "locusMembers": [
                {
                    "id": 1,
                    "ursTaxid": "URS_ALLOWED",
                    "regionId": 86118093,
                    "locusId": 155095,
                    "membershipStatus": "member",
                }
            ],
        }
    ]


def test_normal_user_cannot_sideload(client: TestClient) -> None:
    response = client.get(
        "/locus?sideload=locusMembers",
        headers=auth_header(client, "normal"),
    )

    assert response.status_code == 403


def test_normal_user_gets_locus_fields_only(client: TestClient) -> None:
    response = client.get(
        "/locus?regionId=41412159",
        headers=auth_header(client, "normal"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body[0]["id"] == 155107
    assert "locusMembers" not in body[0]


def test_limited_user_is_restricted_to_allowed_regions(client: TestClient) -> None:
    response = client.get("/locus", headers=auth_header(client, "limited"))

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [155095]


def test_limited_user_cannot_request_other_region(client: TestClient) -> None:
    response = client.get(
        "/locus?regionId=41412159",
        headers=auth_header(client, "limited"),
    )

    assert response.status_code == 403


def test_sorting_and_pagination(client: TestClient) -> None:
    response = client.get(
        "/locus?sortBy=memberCount&sortOrder=desc&limit=1",
        headers=auth_header(client, "admin"),
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [155095]
