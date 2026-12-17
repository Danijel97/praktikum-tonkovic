# AI log

Za svako značajnije korištenje AI alata dodaj jedan zapis (najnoviji na vrh). Ne treba roman — tri do pet rečenica je dovoljno.

Ocjenjuje se **iskrenost i kritičnost**, ne koliko si AI koristio.

---

## Predložak

### YYYY-MM-DD · lab-XX · kratki naslov

- **Alat:** (npr. ChatGPT, Claude, Copilot, Cursor)
- **Za što:** što si tražio
- **Što je predložio:** ukratko ili poveznica na commit
- **Što sam provjerio / ispravio:** što nije radilo, što si promijenio, kako si testirao
- **Što sam naučio:**

---

## Zapisi

<!-- Tvoji zapisi ispod ove linije. -->

### 2026-12-16 · lab-08 · Ansible web serveri

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri pripremi testnih servera i dva jednostavna Ansible playbooka.
- **Što je predložio:** SSH inventory, module apt, file, copy, template i service, varijablu naslov te handler za nginx.
- **Što sam provjerio / ispravio:** Oba servera vraćaju pong. Nakon greške instalacije dodana je provjera nedostajućih APT popisa. Prvo uspješno pokretanje daje changed=8, drugo changed=0 za oba servera, bez grešaka; HTTP provjere u playbooku prolaze.
- **Što sam naučio:** Inventory grupira servere, predložak koristi varijable, handler reagira na promjene, a changed=0 potvrđuje idempotentnost.



### 2026-12-16 · lab-07 · Objava imagea u GHCR

- **Alat:** ChatGPT.
- **Za što:** Nadogradnja CI-ja za objavu Docker imagea u GHCR nakon mergea u main i priprema staging konfiguracije.
- **Što je predložio:** Prijavu GITHUB_TOKEN-om, packages: write, tagove SHA i latest te APP_VERSION upisan tijekom builda.
- **Što sam provjerio / ispravio:** Lint i svih 13 testova prolaze. Lokalni build uspijeva, printenv vraća lab-07-check, a staging Compose konfiguracija prolazi validaciju. APP_VERSION uklonjen je iz .env i .env.example prema profesorovu ispravku. Provjera GHCR objave i staginga slijedi nakon mergea.
- **Što sam naučio:** Razliku između provjere imagea na PR-u i objave nakon mergea te kako runtime varijabla može pregaziti verziju iz imagea.


### 2026-12-04 · lab-06 · Build Docker imagea u CI-ju

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri nadogradnji GitHub Actions workflowa za build Docker imagea na svaki PR.
- **Što je predložio:** Zaseban build job koji čeka uspješan test job, koristi Docker Buildx i gradi image iz mape app uz push: false.
- **Što sam provjerio / ispravio:** Lokalni lint i svih 13 testova prolaze. Docker image uspješno je izrađen lokalno. Provjera workflowa na GitHubu još slijedi.
- **Što sam naučio:** needs povezuje jobove tako da build čeka uspješne provjere, a push: false znači da se image ne objavljuje u registry.

### 2026-12-01 · lab-05 · Docker Compose

- **Alat:** ChatGPT.
- **Za što:** Pomoc pri izradi Compose konfiguracije i skripte za provjeru servisa.
- **Što je predložio:** API, PostgreSQL i Redis, healthcheckove, service_healthy, named volume i automatsko ucitavanje SQL sheme.
- **Što sam provjerio / ispravio:** Sva tri servisa su healthy i skripta vraca OK. Utakmica ostaje nakon down i up, .env nije pracen Gitom, lint i svih 13 testova prolaze.
- **Što sam naučio:** Pokretanje stacka Composeom i provjeru trajnosti podataka.

### 2026-11-11 · lab-04 · Dockerfile za API

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri izradi jednostavnog Dockerfilea prema uputama kolegija, uz objašnjenje naredbi.
- **Što je predložio:** Multi-stage Dockerfile s python:3.12-slim, korisnikom app, HEALTHCHECK provjerom i .dockerignore datotekom te povezivanje servisa Docker mrežom.
- **Što sam provjerio / ispravio:** Build je uspio; image ima 191 MB, whoami vraća app, a /health iz API kontejnera vraća status ok. Docker prikazuje healthy, pregledao sam slojeve imagea te lint i svih 13 testova prolaze.
- **Što sam naučio:** Razliku između imagea i kontejnera, ulogu dviju faza builda, korisnika bez root ovlasti, build cachea i povezivanja kontejnera po imenima na Docker mreži.

### 2026-11-10 · lab-03 · API za rezultate amaterske lige

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri izradi jednostavnog API-ja uz PostgreSQL i Redis, testova, dokumentacije i CI postavki, uz objašnjenja koda.
- **Što je predložio:** Kod za unos i dohvat utakmica, Redis cache na 30 sekundi, /health provjeru oba servisa i testove sa simuliranim vezama.
- **Što sam provjerio / ispravio:** Lokalno sam unio i dohvatio probnu utakmicu te provjerio odgovor 503 nakon zaustavljanja svakog servisa i 200 nakon oporavka. Ruff je ispravio dupli import i redoslijed importa; lint i svih 13 testova prolaze.
- **Što sam naučio:** Ulogu baze i cachea, značenje HTTP statusa 200, 201, 422 i 503 te način provjere API-ja kroz Swagger i curl.

### 2026-11-03 · lab-02 · Provjera zauzeća diska

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri izradi jednostavne Bash skripte za provjeru zauzeća diska.
- **Što je predložio:** Skriptu scripts/check-disk.sh s podesivim pragom, provjerom unosa i izlaznim kodovima 0, 1 i 2.
- **Što sam provjerio / ispravio:** Provjera sintakse prošla je bez greške. Dva uzastopna pokretanja vratila su 0, prag 0 vratio je upozorenje i kod 1, a unos abc grešku i kod 2.
- **Što sam naučio:** Kako pročitati zauzeće diska, usporediti ga s pragom i izlaznim kodom razlikovati uspjeh, upozorenje i grešku.

### 2026-11-03 · setup · Priprema okruženja i opis projekta

- **Alat:** ChatGPT.
- **Za što:** Pomoć pri pripremi Windows/WSL okruženja i ispunjavanju opisa projekta Rezultati amaterske lige.
- **Što je predložio:** Korake instalacije i provjere alata, postavljanje Git i SSH pristupa te opis komponenti i stacka u README-u.
- **Što sam provjerio / ispravio:** Izvršio sam naredbe i provjerio rezultate. Nakon zastoja WSL-a i rušenja Dockera ponovno sam pokrenuo okruženje; hello-world i make check prošli su, a Kubernetes čvor imao je status Ready. Aplikacija još nije implementirana.
- **Što sam naučio:** Razliku između GitHub korisničkog imena i Git imena autora te osnovnu provjeru Docker i Kubernetes okruženja.
