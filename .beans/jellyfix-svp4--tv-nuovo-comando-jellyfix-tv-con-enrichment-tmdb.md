---
# jellyfix-svp4
title: 'tv: nuovo comando jellyfix tv con enrichment TMDb'
status: in-progress
type: feature
priority: normal
created_at: 2026-02-20T10:39:56Z
updated_at: 2026-02-20T18:20:57Z
parent: jellyfix-3md4
---

## Obiettivo

Nuovo comando `jellyfix tv` che aggiunge il titolo dell'episodio al nome file tramite TMDb TV API.

```
Battlestar Galactica 1x01 - 33 minuti.mkv
→ Battlestar Galactica S01E01 - 33 Minutes.mkv
```

Formato output: `{Show Name} S{XX}E{YY} - {Episode Title}.ext`

Fallback senza API key → comportamento identico a `rename` (solo normalizzazione pattern).

## Opzioni CLI

| Opzione | Short | Descrizione |
|---|---|---|
| `--dry-run` | `-n` | Mostra senza applicare |
| `--recursive` | `-r` | Ricorsivo |
| `--language` | `-l` | Lingua TMDb (default: `it-IT`) |
| `--auto` | | Sceglie automaticamente primo risultato TMDb |
| `--show` | | Nome show da usare per la ricerca (sovrascrive inferenza automatica) |

## Flusso

1. Controlla API key → se assente, avvisa e usa solo `collect_renames` (pattern puro)
2. Per ogni file: `parse_tv_filename` → `(show_name, season, episode)`
3. `search_tv(show_name, ...)` → lista show
4. Se multipli e non `--auto` → selezione interattiva (una volta per show, non per episodio)
5. `get_episode(show_id, season, episode, api_key, language)` → titolo episodio
6. Costruisce: `f"{show_name} S{season:02d}E{episode:02d} - {episode_title}{ext}"`

## File da creare/modificare

- [ ] `src/jellyfix/tmdb.py` — aggiungere `search_tv`, `get_episode`
- [ ] `src/jellyfix/tv.py` — nuovo modulo con `parse_tv_filename`
- [ ] `src/jellyfix/cli.py` — aggiungere comando `tv`
- [ ] `tests/test_tv.py` — test per `parse_tv_filename`
- [ ] `tests/test_tmdb.py` — test per `search_tv` e `get_episode` (con pytest-httpx)
- [ ] `tests/test_cli.py` — nuovi test per comando `tv`

Codeberg issue: #10
