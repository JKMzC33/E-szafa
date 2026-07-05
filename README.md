# Wirtualna Szafa (eszafa)

Mobilna aplikacja (Android) będąca **cyfrowym bliźniakiem garderoby**: katalog
ubrań ze zdjęciami, informacja w którym fizycznym **kontenerze** znajduje się dane
ubranie oraz składanie **outfitów**.

Kluczowa zasada modelu: **wszystko jest kontenerem** (szafa, kosz na brudy, pudło
w piwnicy). Każde ubranie znajduje się zawsze w dokładnie jednym kontenerze —
przeniesienie ubrania to zmiana jego kontenera.

## Stos technologiczny

- **Python** + **Flet** (Material Design, build do APK przez `flet build apk`)
- **SQLite** — lokalna baza w katalogu danych aplikacji
- **Pillow** — generowanie miniatur (~300px)
- W pełni offline, bez logowania, bez backendu

## Struktura projektu

```
src/
├─ main.py            # punkt wejścia: routing, motyw, inicjalizacja DB
├─ config.py          # ścieżki (katalog danych, folder zdjęć)
├─ constants.py       # enumy typów kontenerów, domyślne seed-dane
├─ db/                # połączenie SQLite + pełny schemat + seed
├─ models/            # warstwa dostępu do danych (repository)
├─ services/          # zdjęcia/miniatury, backup, dostępność outfitów
├─ views/             # ekrany aplikacji
└─ ui/                # komponenty współdzielone (karty, bottom sheety, chipy)
```

## Uruchomienie (development)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flet run src/main.py
```

> **Uwaga o wersji Pythona:** `flet build apk` działa najstabilniej na Pythonie
> **3.11–3.12**. Na nowszych wersjach zależności łańcucha budowania mogą się nie
> zbudować.

## Budowanie APK

```powershell
flet build apk
```

## Etapy implementacji

1. **Szkielet** — nawigacja, pełny schemat SQLite, seed. ✅
2. **MVP** — dodawanie ubrania (zdjęcie + kategoria + kontener), siatka, szczegóły, przenoszenie, usuwanie. ✅
3. **Tagi i filtry** — grupy tagów, filtrowanie (kategoria + tagi + tekst), multi-select, akcje zbiorcze. ✅
4. **Outfity** — kreator (multi-select), status dostępności, „pokaż outfity z ubraniem". ✅
5. **Szlif** — backup/eksport (ZIP: baza + zdjęcia) i import w Ustawieniach. ✅ (pozostaje: ikona + `flet build apk`)
