import os

import pytest
from redis import Redis

from app import create_app


@pytest.fixture()
def redis_client():
    client = Redis(
        host=os.getenv("REDIS_HOST", "test-redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=1,
        decode_responses=True,
    )

    client.flushdb()
    yield client
    client.flushdb()


@pytest.fixture()
def client():
    application = create_app()
    application.config.update(TESTING=True)

    with application.test_client() as test_client:
        yield test_client


def test_homepage_and_visit_counter(client, redis_client):
    first_response = client.get("/")
    second_response = client.get("/")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert b"Visit" in second_response.data
    assert int(redis_client.get("website_visits")) == 2


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"