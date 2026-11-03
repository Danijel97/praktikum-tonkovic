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
