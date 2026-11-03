#!/usr/bin/env bash
# Provjerava zauzeće diska na kojem je korisnikova početna mapa.
# Pokretanje: ./scripts/check-disk.sh [prag]
# Primjer: ./scripts/check-disk.sh 80
# Izlazni kodovi: 0 = OK, 1 = upozorenje, 2 = greška.
set -euo pipefail

prag="${1:-80}"

if (( $# > 1 )); then
    echo "GREŠKA: Koristi $0 [prag]" >&2
    exit 2
fi

if [[ ! "$prag" =~ ^(0|[1-9][0-9]?|100)$ ]]; then
    echo "GREŠKA: Prag mora biti cijeli broj od 0 do 100." >&2
    exit 2
fi

if ! zauzece=$(df --output=pcent "$HOME" | tail -n 1 | tr -d ' %'); then
    echo "GREŠKA: Nije moguće pročitati zauzeće diska." >&2
    exit 2
fi

if [[ ! "$zauzece" =~ ^[0-9]+$ ]]; then
    echo "GREŠKA: Dobiveno zauzeće nije broj." >&2
    exit 2
fi

if (( zauzece > prag )); then
    echo "UPOZORENJE: Disk je zauzet ${zauzece}%, prag je ${prag}%." >&2
    exit 1
fi

echo "OK: Disk je zauzet ${zauzece}%, prag je ${prag}%."
exit 0
