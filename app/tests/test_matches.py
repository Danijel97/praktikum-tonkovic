import json
from unittest.mock import patch

import psycopg
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

# Zajednicki probni podaci za testove.
MATCH_DATA = {
    "home_team": "NK Otočac",
    "away_team": "NK Ogulin",
    "home_score": 2,
    "away_score": 1,
}


def test_add_match():
    with patch("main.get_db") as mock_db:
        with patch("main.get_redis") as mock_redis:
            connection = mock_db.return_value.__enter__.return_value
            connection.execute.return_value.fetchone.return_value = (1,)

            response = client.post("/matches", json=MATCH_DATA)

            # Provjeri jesu li podaci predani SQL upitu.
            parameters = connection.execute.call_args.args[1]
            assert parameters == ("NK Otočac", "NK Ogulin", 2, 1)

            # Nakon unosa stari cache mora biti obrisan.
            cache = mock_redis.return_value.__enter__.return_value
            cache.delete.assert_called_once_with("matches")

    assert response.status_code == 201
    assert response.json() == {"id": 1, **MATCH_DATA}


# Svaki redak predstavlja jedan neispravan unos.
@pytest.mark.parametrize(
    "field, value",
    [
        ("home_team", ""),
        ("away_team", "   "),
        ("home_score", -1),
        ("away_score", 1.5),
    ],
)
def test_invalid_match(field, value):
    data = MATCH_DATA.copy()
    data[field] = value

    with patch("main.get_db") as mock_db:
        response = client.post("/matches", json=data)

    assert response.status_code == 422
    mock_db.assert_not_called()


def test_add_match_database_unavailable():
    with patch("main.get_db") as mock_db:
        mock_db.side_effect = psycopg.OperationalError("Baza ne radi")

        response = client.post("/matches", json=MATCH_DATA)

    assert response.status_code == 503


def test_get_matches_from_cache():
    matches = [{"id": 1, **MATCH_DATA}]

    with patch("main.get_redis") as mock_redis:
        with patch("main.get_db") as mock_db:
            cache = mock_redis.return_value.__enter__.return_value
            cache.get.return_value = json.dumps(matches)

            response = client.get("/matches")

            # Ako postoji cache, baza se ne treba pozivati.
            mock_db.assert_not_called()

    assert response.status_code == 200
    assert response.json() == matches


def test_get_matches_from_database():
    matches = [{"id": 1, **MATCH_DATA}]

    with patch("main.get_redis") as mock_redis:
        with patch("main.get_db") as mock_db:
            cache = mock_redis.return_value.__enter__.return_value
            cache.get.return_value = None

            connection = mock_db.return_value.__enter__.return_value
            cursor = connection.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = matches

            response = client.get("/matches")

            # Rezultat iz baze mora se spremiti u cache na 30 sekundi.
            cache.setex.assert_called_once_with(
                "matches", 30, json.dumps(matches)
            )

    assert response.status_code == 200
    assert response.json() == matches
