# Zadanie: Zbuduj mobilną aplikację "Wirtualna Szafa" (Python + Flet, Android)

## Kontekst i cel

Moja dziewczyna ma małą szafę i dużo ubrań — nie widać, co gdzie jest. Aplikacja ma być **cyfrowym bliźniakiem garderoby**: katalog wszystkich ubrań ze zdjęciami, z informacją, w którym fizycznym miejscu (kontenerze) dane ubranie aktualnie się znajduje, oraz z możliwością składania outfitów.

Kluczowa zasada modelu: **wszystko jest kontenerem** — szafa, druga szafa, kosz na brudy, pudło w piwnicy. Każde ubranie znajduje się zawsze w dokładnie jednym kontenerze. Przeniesienie ubrania = zmiana jego kontenera. Dzięki temu zawsze wiadomo, czy ciuch jest w szafie, czy w praniu.

## Stos technologiczny (wymagany)

- **Język:** Python
- **Framework UI:** Flet (Material Design, build do APK przez `flet build apk`)
- **Baza danych:** SQLite, lokalna, plik w katalogu danych aplikacji
- **Zdjęcia:** zapisywane jako pliki w katalogu aplikacji; w bazie tylko ścieżki. Przy zapisie generuj miniaturę ~300px (Pillow) i używaj miniatur we wszystkich siatkach/listach (wydajność!)
- Aplikacja w pełni offline, bez logowania, bez backendu

## Model danych

### Container (kontener)
- `id`, `name` (np. "Szafa sypialnia", "Kosz na brudy"), `type` (wardrobe | laundry | storage | other), `icon`/`color`
- Domyślnie utwórz przy pierwszym uruchomieniu: "Szafa" i "Kosz na brudy"

### Category (kategoria — "mocna")
- `id`, `name`, `sort_order`
- **Każde ubranie ma dokładnie JEDNĄ kategorię (pole obowiązkowe).** Kategoria to typ ubrania: Sukienki, Bluzki, Spodnie, Spódnice, Swetry, Kurtki, Buty, Akcesoria, Bielizna. Użytkownik może dodawać/edytować/usuwać kategorie i zmieniać ich kolejność.

### TagGroup + Tag (tagi — "lekkie")
- `TagGroup`: `id`, `name` — grupy tagów, domyślnie: **Styl**, **Sezon**, **Okazja**
- `Tag`: `id`, `name`, `tag_group_id`, opcjonalnie `color`
- **Każde ubranie może mieć DOWOLNIE WIELE tagów (relacja wiele-do-wielu przez tabelę ItemTag).** Tagi są w pełni opcjonalne.
- Przykłady: Styl → boho, baggy, elegancki, sportowy, casual; Sezon → letni, zimowy, wiosenny, jesienny, całoroczny; Okazja → praca, randka, impreza, dom
- Użytkownik może tworzyć własne tagi i grupy tagów. W formularzu dodawania ubrania tagi wybiera się jako klikalne chipy pogrupowane po grupach, z możliwością szybkiego dodania nowego taga w locie.

### ClothingItem (ubranie)
- `id`, `name` (opcjonalna, np. "Czarna sukienka H&M"), `photo_path`, `thumbnail_path`
- `category_id` → Category (obowiązkowe, dokładnie jedna)
- `container_id` → Container (obowiązkowe — aktualna lokalizacja)
- tagi przez tabelę `ItemTag(item_id, tag_id)`
- opcjonalne: `color`, `size`, `brand`, `notes`, `created_at`

### Outfit + OutfitItem
- `Outfit`: `id`, `name`, opcjonalnie tagi (te same grupy tagów co ubrania — np. outfit "letni", "randka")
- `OutfitItem(outfit_id, item_id)` — wiele-do-wielu
- Przy wyświetlaniu outfitu pokaż status dostępności każdego elementu: ✅ jeśli w kontenerze typu wardrobe/storage, 🧺 jeśli w koszu na brudy. Outfit oznacz jako "dostępny", gdy wszystkie elementy są dostępne.

### MovementLog (opcjonalnie, etap późniejszy)
- `item_id`, `from_container_id`, `to_container_id`, `timestamp` — historia przenosin

## Ekrany

1. **Ekran główny — lista kontenerów:** kafelki z nazwą, ikoną i licznikiem ubrań. Przycisk dodania kontenera. Dolna nawigacja: Kontenery | Wszystkie ubrania | Outfity | Ustawienia.
2. **Widok kontenera / wszystkich ubrań:** siatka miniatur (2–3 kolumny). U góry poziomo przewijane chipy kategorii (mocny filtr — wybór jednej). Przycisk "Filtry" otwiera bottom sheet z tagami pogrupowanymi po grupach (można zaznaczyć wiele — logika: OR w ramach grupy, AND między grupami) + pasek wyszukiwania po nazwie. Długie przytrzymanie = tryb multi-select → akcja zbiorcza "Przenieś do…" (ważne: przeniesienie 8 rzeczy do prania naraz).
3. **Szczegóły ubrania:** duże zdjęcie, kategoria, chipy tagów, lokalizacja, metadane. Główny przycisk **"Przenieś do…"** (bottom sheet z listą kontenerów — maks. 2 tapnięcia, to najczęstsza akcja w aplikacji). Dodatkowo: Edytuj, Usuń, "Pokaż outfity z tym ubraniem".
4. **Dodawanie/edycja ubrania:** zdjęcie z aparatu lub galerii → wybór kategorii (obowiązkowy) → wybór kontenera (domyślnie ostatnio używany) → tagi (opcjonalne chipy) → opcjonalne pola. Po zapisie przycisk **"Zapisz i dodaj następne"** (scenariusz katalogowania całej szafy jednym ciągiem — minimalizuj liczbę tapnięć).
5. **Outfity:** lista zestawów (kolaż miniatur + status dostępności). Kreator: wybór ubrań per kategoria (np. przewijane karuzele góra/dół/buty/akcesoria) albo z siatki z multi-select.
6. **Ustawienia:** zarządzanie kontenerami, kategoriami, grupami tagów i tagami; eksport/backup (zip = baza + zdjęcia) i import.

## Etapy implementacji (w tej kolejności)

1. **Szkielet:** projekt Flet, nawigacja, schemat SQLite (wszystkie tabele od razu), seed domyślnych danych. Przetestuj wybór zdjęcia (FilePicker/aparat) na realnym urządzeniu NA POCZĄTKU — to najbardziej ryzykowny element.
2. **MVP:** dodawanie ubrania ze zdjęciem + kategorią + kontenerem, siatka miniatur, szczegóły, przenoszenie między kontenerami, usuwanie.
3. **Tagi i filtry:** system tagów z grupami, filtrowanie (kategoria + tagi + tekst), multi-select i akcje zbiorcze.
4. **Outfity:** kreator, status dostępności.
5. **Szlif:** backup/eksport, ikona aplikacji, `flet build apk`.

## Wymagania jakościowe

- Kod podzielony na moduły: `models/` (dostęp do bazy), `views/` (ekrany), `services/` (zdjęcia, miniatury, backup), `main.py`
- Wszystkie operacje na bazie przez jedną warstwę dostępu (repository), z parametryzowanymi zapytaniami
- Interfejs po polsku
- Obsłuż stany puste (brak ubrań, brak outfitów) przyjaznymi komunikatami z podpowiedzią akcji
- Miniatury + lazy loading w siatkach; aplikacja ma działać płynnie przy 300+ ubraniach
- Usunięcie kategorii/kontenera/taga używanego przez ubrania: zapytaj użytkownika i pozwól przenieść ubrania do innej kategorii/kontenera (nie usuwaj ubrań kaskadowo)

Zacznij od etapu 1: pokaż strukturę projektu, pełny schemat bazy w kodzie i działający szkielet nawigacji, a potem przechodź kolejno przez etapy.
