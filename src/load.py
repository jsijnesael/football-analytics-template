# src/load.py
from pathlib import Path
import pandas as pd
from statsbombpy import sb

CACHE = Path("data/cache")
CACHE.mkdir(parents=True, exist_ok=True)


def competitions():
    """Alle beschikbare competitie-seizoenen."""
    return sb.competitions()


def find_ids(competition_name, season_name):
    """Zoek competition_id en season_id op naam. Voorkomt overtypfouten."""
    c = sb.competitions()
    row = c[(c.competition_name == competition_name) & (c.season_name == season_name)]
    if row.empty:
        raise ValueError(f"Niet gevonden: {competition_name} {season_name}")
    r = row.iloc[0]
    return int(r.competition_id), int(r.season_id)


def matches(competition_id, season_id):
    f = CACHE / f"matches_{competition_id}_{season_id}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    df = sb.matches(competition_id=competition_id, season_id=season_id)
    df.to_parquet(f)
    return df


def events(match_id):
    f = CACHE / f"events_{match_id}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    df = sb.events(match_id=match_id)
    df.to_parquet(f)
    return df


def season_events(competition_id, season_id, limit=None):
    """Alle events van een heel seizoen in één DataFrame. Duurt de eerste keer lang."""
    f = CACHE / f"season_{competition_id}_{season_id}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    m = matches(competition_id, season_id)
    ids = m.match_id.tolist()[:limit]
    frames = []
    for i, mid in enumerate(ids, 1):
        print(f"{i}/{len(ids)}  match {mid}", end="\r")
        frames.append(events(mid))
    df = pd.concat(frames, ignore_index=True)
    df.to_parquet(f)
    return df