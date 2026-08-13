import os

import pytest
from redis import Redis

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def redis_client():
    client = Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True
    )

    client.flushdb()

    yield client

    client.flushdb()


# TEST 1
# Check that the homepage loads
def test_homepage_status(client):
    response = client.get("/")

    assert response.status_code == 200


# TEST 2
# Check that your website contains expected text
def test_homepage_content(client):
    response = client.get("/")

    assert b"Cloud" in response.data


# TEST 3
# Check invalid pages return 404
def test_invalid_page(client):
    response = client.get("/this-page-does-not-exist")

    assert response.status_code == 404


# TEST 4
# Check Redis is reachable
def test_redis_connection(redis_client):
    assert redis_client.ping() is True


# TEST 5
# Check visitor counter increases
def test_visitor_counter(client, redis_client):
    client.get("/")
    client.get("/")

    visits = redis_client.get("website_visits")

    assert visits is not None
    assert int(visits) == 2


# TEST 6
# Check health endpoint
def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200


# TEST 7
# Check health endpoint JSON
def test_health_json(client):
    response = client.get("/health")

    data = response.get_json()

    assert data["status"] == "healthy"
    assert data["redis"] == "connected"