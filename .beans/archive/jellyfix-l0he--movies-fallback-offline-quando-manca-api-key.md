---
# jellyfix-l0he
title: 'movies: fallback offline quando manca API key'
status: completed
type: feature
priority: normal
created_at: 2026-02-20T10:39:39Z
updated_at: 2026-02-20T18:03:33Z
parent: jellyfix-3md4
---

## Obiettivo

Invece di uscire con errore quando manca la API key, eseguire un renaming semplificato basato solo sul parsing del filename.

## Comportamento target

| Situazione | Flusso |
|---|---|
| API key presente | Come ora: TMDb lookup → `Titolo TMDb (Anno).ext` |
| API key assente | Fallback: parse filename → `Titolo pulito (Anno).ext` oppure `Titolo.ext` se no anno |

## Modifiche

### `src/jellyfix/cli.py` — comando `movies`

Sostituire il blocco errore con:
```python
api_key = os.environ.get("TMDB_API_KEY") or get_api_key()
offline = not api_key
if offline:
    console.print("[yellow]No API key — running in offline mode (filename-only).[/yellow]")
```

Nel loop per ogni file, aggiungere ramo `if offline` prima della chiamata TMDb:
```python
if offline:
    new_name = f"{title} ({year}){file_path.suffix}" if year else f"{title}{file_path.suffix}"
    new_path = file_path.parent / new_name
    if new_path != file_path:
        renames.append((file_path, new_path))
    continue
```

### `tests/test_cli.py`

- [x] Aggiornare `test_movies_no_api_key`: ora non deve uscire con errore ma rinominare (offline mode)
- [x] Aggiungere `test_movies_offline_with_year`
- [x] Aggiungere `test_movies_offline_without_year`

Codeberg issue: #8

## Summary of Changes

- : sostituito l'uscita con errore con flag `offline`; aggiunto branch nel loop prima della chiamata TMDb
- : aggiornato `test_movies_no_api_key` + aggiunti `test_movies_offline_with_year` e `test_movies_offline_without_year`
- `README.md`: aggiunta sezione Offline mode con tabella esempi
