import os

import psycopg
import redis
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import JSONResponse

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
