import json
import os

import psycopg
import redis
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

# Ucitaj postavke iz lokalne .env datoteke.
load_dotenv()

app = FastAPI(title="Rezultati amaterske lige")


# Povezivanje s PostgreSQL bazom.
def get_db():
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        user=os.getenv("POSTGRES_USER", "app"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        dbname=os.getenv("POSTGRES_DB", "app"),
        connect_timeout=3,
    )


# Povezivanje s Redisom.
def get_redis():
    return redis.Redis.from_url(
        os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"),
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )


@app.get("/")
def root():
    return {
        "message": "Rezultati amaterske lige",
        "version": os.getenv("APP_VERSION", "dev"),
    }


@app.get("/health")
def health():
    postgres_ok = False
    redis_ok = False

    # Provjeri moze li baza izvrsiti jednostavan upit.
    try:
        with get_db() as connection:
            connection.execute("SELECT 1")
        postgres_ok = True
    except psycopg.Error:
        postgres_ok = False

    # Provjeri odgovara li Redis na PING.
    try:
        with get_redis() as cache:
            redis_ok = cache.ping()
    except redis.RedisError:
        redis_ok = False

    # API je zdrav samo ako oba servisa rade.
    if postgres_ok and redis_ok:
        status_code = 200
        status = "ok"
    else:
        status_code = 503
        status = "error"

    return JSONResponse(
        status_code=status_code,
        content={
            "status": status,
            "postgres": postgres_ok,
            "redis": redis_ok,
        },
    )
# Podaci koje korisnik salje pri unosu utakmice.
class Match(BaseModel):
    home_team: str = Field(min_length=1, max_length=100, pattern=r"\S")
    away_team: str = Field(min_length=1, max_length=100, pattern=r"\S")
    home_score: int = Field(ge=0, strict=True)
    away_score: int = Field(ge=0, strict=True)


@app.post("/matches", status_code=201)
def add_match(match: Match):
    # Spremi utakmicu u bazu i dohvati njezin ID.
    try:
        with get_db() as connection:
            cursor = connection.execute(
                """
                INSERT INTO matches
                    (home_team, away_team, home_score, away_score)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (
                    match.home_team,
                    match.away_team,
                    match.home_score,
                    match.away_score,
                ),
            )
            match_id = cursor.fetchone()[0]
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Spremanje u bazu nije uspjelo",
        ) from None

    # Obrisi stari popis iz cachea jer imamo novi rezultat.
    try:
        with get_redis() as cache:
            cache.delete("matches")
    except redis.RedisError:
        pass  # Utakmica je vec spremljena u PostgreSQL.

    return {
        "id": match_id,
        "home_team": match.home_team,
        "away_team": match.away_team,
        "home_score": match.home_score,
        "away_score": match.away_score,
    }
@app.get("/matches")
def get_matches():
    # Prvo potrazi spremljeni popis u Redisu.
    try:
        with get_redis() as cache:
            saved_matches = cache.get("matches")

        if saved_matches is not None:
            return json.loads(saved_matches)
    except redis.RedisError:
        pass  # Ako Redis ne radi, citamo iz baze.

    # Ako nema popisa u cacheu, dohvati ga iz PostgreSQL-a.
    try:
        with get_db() as connection:
            with connection.cursor(row_factory=dict_row) as cursor:
                cursor.execute(
                    """
                    SELECT id, home_team, away_team, home_score, away_score
                    FROM matches
                    ORDER BY id DESC
                    """
                )
                matches = cursor.fetchall()
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Dohvat iz baze nije uspio",
        ) from None

    # Spremi popis u Redis na 30 sekundi.
    try:
        with get_redis() as cache:
            cache.setex("matches", 30, json.dumps(matches))
    except redis.RedisError:
        pass

    return matches
