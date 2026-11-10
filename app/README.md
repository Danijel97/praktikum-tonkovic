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
