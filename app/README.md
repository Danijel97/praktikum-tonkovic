# Rezultati amaterske lige

Jednostavna aplikacija za unos i dohvat rezultata nogometnih utakmica.

## Komponente

- FastAPI: API za unos i dohvat rezultata.
- PostgreSQL: trajno spremanje utakmica.
- Redis: privremeno spremanje popisa rezultata na 30 sekundi.

Nakon unosa nove utakmice brise se stari popis iz Redisa.
Ako Redis nije dostupan, rezultati se dohvaćaju iz PostgreSQL-a.

## Lokalno pokretanje

Sve naredbe izvode se iz korijenske mape repozitorija.
Potrebni su Python 3.12 i pokrenut Docker Desktop s WSL integracijom.

### 1. Postavke

Ako .env jos ne postoji:

```bash
cp .env.example .env
```

U .env postaviti vlastiti POSTGRES_PASSWORD.
Stvarna lozinka ne sprema se u Git.

### 2. Baza i Redis

Pri prvom postavljanju:

```bash
docker run -d --name pg --env-file .env -p 127.0.0.1:5432:5432 -v praktikum-pgdata:/var/lib/postgresql/data postgres:16
docker run -d --name redis -p 127.0.0.1:6379:6379 redis:7
```

Ako kontejneri vec postoje i zaustavljeni su:

```bash
docker start pg redis
```

Provjera spremnosti:

```bash
docker exec pg pg_isready -h 127.0.0.1 -U app
docker exec redis redis-cli ping
```

Kad PostgreSQL prihvaca veze, napraviti tablicu:

```bash
docker exec -i pg psql -v ON_ERROR_STOP=1 -U app -d app < app/schema.sql
```

Podaci baze cuvaju se u volumenu praktikum-pgdata.
Lozinka iz .env postavlja se pri prvoj inicijalizaciji tog volumena.

### 3. API

```bash
make install
source .venv/bin/activate
make run
```

API: http://localhost:8000
Interaktivna dokumentacija: http://localhost:8000/docs

Terminal s API-jem ostaviti otvoren.
Ostale naredbe pokretati u drugom terminalu.

## Endpointi

| Metoda | Putanja | Namjena |
|---|---|---|
| GET | / | Naziv aplikacije i verzija |
| GET | /health | Provjera PostgreSQL-a i Redisa |
| POST | /matches | Unos utakmice |
| GET | /matches | Dohvat popisa utakmica |

Primjer podataka za POST /matches:

```json
{
  "home_team": "NK Otočac",
  "away_team": "NK Ogulin",
  "home_score": 2,
  "away_score": 1
}
```

Uspjesan unos vraca 201 i podatke utakmice s dodijeljenim ID-jem.
Neispravni podaci vracaju 422.
Nazivi ne smiju biti prazni, a golovi moraju biti cijeli brojevi
veci ili jednaki nuli.

## Health provjera

/health izvrsava SELECT 1 u PostgreSQL-u i PING u Redisu.

- 200: oba servisa rade.
- 503: barem jedan servis ne radi.

Primjer provjere pada Redisa i oporavka:

```bash
docker stop redis
curl -i http://localhost:8000/health
docker start redis
docker exec redis redis-cli ping
curl -i http://localhost:8000/health
```

Nakon pokretanja treba pricekati spremnost servisa.
PostgreSQL se moze provjeriti na isti nacin, naredbama
docker stop pg i docker start pg, uz pg_isready prije zavrsne provjere.

## Testovi

U terminalu s aktivnim virtualnim okruzenjem:

```bash
make lint
make test
```

Testovi simuliraju veze s bazom i Redisom pa ne trebaju pokrenute servise.
Provjeravaju health kombinacije, unos utakmice, validaciju podataka,
nedostupnost baze pri unosu te dohvat iz Redisa i baze.

GitHub Actions pokrece lint i testove na pull requestu.

## Pokretanje API-ja u Dockeru — lab-04

Dockerfile koristi dvije faze: instalaciju Python biblioteka i
zavrsni image za pokretanje aplikacije.

Koristi se python:3.12-slim, a API radi kao korisnik app (UID 10001).
Ovisnosti se kopiraju prije aplikacijskog koda radi koristenja build cachea.
.dockerignore izostavlja lokalne postavke, testove i razvojne datoteke.
Lozinke se predaju pri pokretanju kroz --env-file .env.

Sve naredbe izvode se iz korijenske mape repozitorija.

### Build i provjera imagea

```bash
docker build -t liga-api:lab-04 app/
docker images liga-api
docker run --rm liga-api:lab-04 whoami
docker history liga-api:lab-04
```

Lokalno izmjereno tijekom lab-04:
- velicina imagea: 191 MB, manje od trazenih 300 MB;
- whoami: app, aplikacija ne radi kao root.

### Mreza i servisi

Prvo pripremiti .env, PostgreSQL, Redis i tablicu prema prethodnim
uputama za lokalno pokretanje.

Sljedece naredbe izvode se samo jednom za stvaranje mreze i povezivanje
postojecih kontejnera. Ako mreza ili veze vec postoje, preskociti taj korak.

```bash
docker network create praktikum
docker network connect praktikum pg
docker network connect praktikum redis
```

Pokrenuti servise i provjeriti spremnost:

```bash
docker start pg redis
docker exec pg pg_isready -h 127.0.0.1 -U app
docker exec redis redis-cli ping
```

Pricekati accepting connections i PONG.

### Pokretanje API kontejnera

Port 8000 treba biti slobodan. Lokalni make run mora biti zaustavljen.

```bash
docker run -d --name api --network praktikum --env-file .env \
  -e POSTGRES_HOST=pg \
  -e REDIS_URL=redis://redis:6379/0 \
  -p 127.0.0.1:8000:8000 \
  liga-api:lab-04
```

U Docker mrezi pg i redis su nazivi servisa.
localhost unutar API kontejnera oznacava sam API kontejner.

### Provjere

```bash
docker exec api curl -f http://localhost:8000/health
docker ps
curl -f http://localhost:8000/matches
```

Health provjera treba vratiti status ok i obje vrijednosti true.
Docker HEALTHCHECK poziva /health svakih 30 sekundi.
Provjereno je da API kontejner ima status healthy.

### Zaustavljanje i ponovno pokretanje

```bash
docker stop api pg redis
docker start pg redis
docker start api
```

Nakon promjene Dockerfilea ili aplikacije ponovno izgraditi image,
zaustaviti i ukloniti stari API kontejner te ponoviti docker run:

```bash
docker stop api
docker rm api
```

PostgreSQL podatke cuva zaseban volumen praktikum-pgdata.

## Docker Compose — lab-05

Postavke su u lokalnom .env prema .env.example.
Iz korijenske mape repozitorija:

```bash
docker compose up -d --build --wait
docker compose ps
./scripts/healthcheck.sh
```

Compose pokrece API, PostgreSQL (db) i Redis (cache).
API ceka healthy stanje baze i Redisa. Samo API objavljuje port 8000.
SQL shema automatski se ucitava pri prvoj inicijalizaciji baze.
Named volume pgdata cuva podatke nakon uklanjanja kontejnera.

Provjera trajnosti podataka:

```bash
curl -fsS -X POST http://localhost:8000/matches \
  -H "Content-Type: application/json" \
  -d '{"home_team":"Test domacin","away_team":"Test gost","home_score":3,"away_score":2}'
docker compose down
docker compose up -d --wait
./scripts/healthcheck.sh
curl -fsS http://localhost:8000/matches
```

Provjereno: utakmica ostaje nakon down i up.
compose stop zaustavlja kontejnere; down uklanja kontejnere i mrezu.
down -v dodatno brise podatke baze.
Lozinka je u .env, koji nije pracen Gitom.
