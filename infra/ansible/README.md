# LAB-08 — Ansible

Dva Ubuntu kontejnera simuliraju web servere.
Ansible im pristupa SSH ključem i postavlja nginx.

## Datoteke

- inventory.ini: grupa web s hostovima web1 i web2.
- 01-paketi.yml: paketi, direktorij i health datoteka.
- 02-nginx.yml: predlošci, servis, handler i HTTP provjere.
- site.yml: pokreće oba playbooka.
- templates/: HTML i nginx predlošci.
- lab/Dockerfile: testni server sa SSH-om i Pythonom.

Varijabla naslov određuje naslov stranice.
Handler ponovno učitava nginx samo nakon promjene predloška.
Servis koristi sysvinit jer testni kontejneri ne pokreću systemd.
Ako nedostaju APT popisi, preuzimaju se prije instalacije paketa.

## Pokretanje iz korijena repozitorija

Potrebni su Docker Compose, Ansible i OpenSSH klijent.

    mkdir -p infra/ansible/.ssh
    ssh-keygen -t ed25519 -f infra/ansible/.ssh/id_ed25519 -N ""
    docker compose -p praktikum-ansible -f compose.ansible.yaml up -d --build
    cd infra/ansible
    ansible all -m ping
    ansible-playbook site.yml --syntax-check
    ansible-playbook site.yml --diff
    ansible-playbook site.yml --diff

SSH ključ generira se samo jednom; postojeći se ne prepisuje.
Mapa .ssh/ isključena je iz Gita.

## Provjera iz WSL-a

    curl -fsS http://localhost:8081/health
    curl -fsS http://localhost:8082/health

Očekivani odgovori: ok web1 i ok web2.
Stranice su dostupne na http://localhost:8081 i http://localhost:8082.

## Gašenje testnih servera iz korijena repozitorija

    docker compose -p praktikum-ansible -f compose.ansible.yaml down

## Rezultati provjere

Prvo uspješno pokretanje:

```text
PLAY RECAP *********************************************************************
web1                       : ok=13   changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
web2                       : ok=13   changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

Drugo pokretanje, bez promjena:

```text
PLAY RECAP *********************************************************************
web1                       : ok=11   changed=0    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0
web2                       : ok=11   changed=0    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0
```
