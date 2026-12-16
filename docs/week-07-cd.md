# LAB-07 — Continuous Delivery

CI na svaki PR pokreće lint, testove i build imagea.
Na push u main, nakon uspješnih provjera, objavljuje image u GHCR.

Tagovi:
- ghcr.io/danijel97/praktikum-tonkovic:latest
- ghcr.io/danijel97/praktikum-tonkovic:<puni-SHA-commita>

Prijava koristi GITHUB_TOKEN i ovlast packages: write.
APP_VERSION se upisuje u završnu fazu imagea kao SHA commita.
APP_VERSION nije definiran u .env ni .env.example.

## Staging nakon objave

Za privatni paket potrebna je prijava u GHCR tokenom s read:packages.
Token unijeti kroz Dockerov upit za lozinku, bez spremanja u repo.

    docker login ghcr.io -u Danijel97
    docker compose -f compose.yaml -f compose.staging.yaml up -d --no-build --wait
    curl -fsS http://localhost:8000/
    curl -fsS http://localhost:8000/health
    git rev-parse origin/main

Version iz API odgovora mora odgovarati SHA-u origin/main.
Staging koristi postojeću bazu i named volume iz compose.yaml.

## Checkpoint

Nakon mergea, uspješne GHCR objave i provjere checkliste u README-u,
postaviti checkpoint-1 na provjereni commit main grane.
