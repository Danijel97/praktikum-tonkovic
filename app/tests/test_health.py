from unittest.mock import MagicMock, patch

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


# Provjeri sve kombinacije dostupnosti baze i Redisa.
@pytest.mark.parametrize(
    "postgres_ok, redis_ok, expected_code",
    [
        (True, True, 200),
        (False, True, 503),
        (True, False, 503),
        (False, False, 503),
    ],
)
def test_health(postgres_ok, redis_ok, expected_code):
    with patch("main.get_db") as mock_db:
        with patch("main.get_redis") as mock_redis:
            # Lazna veza zamjenjuje stvarnu PostgreSQL vezu.
            if postgres_ok:
                mock_db.return_value = MagicMock()
            else:
                mock_db.side_effect = psycopg.OperationalError(
                    "Baza nije dostupna"
                )

            # Lazni Redis vraca PONG ili prijavljuje gresku.
            if redis_ok:
                cache = mock_redis.return_value.__enter__.return_value
                cache.ping.return_value = True
            else:
                mock_redis.side_effect = redis.ConnectionError(
                    "Redis nije dostupan"
                )

            response = client.get("/health")

    assert response.status_code == expected_code
    assert response.json()["postgres"] == postgres_ok
    assert response.json()["redis"] == redis_ok

    if expected_code == 200:
        assert response.json()["status"] == "ok"
    else:
        assert response.json()["status"] == "error"


def test_root_has_version():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Rezultati amaterske lige"
    assert "version" in response.json()
