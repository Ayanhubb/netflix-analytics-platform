"""Generate a realistic synthetic ``netflix_titles.csv`` for offline runs.

This is used when the real Kaggle file is not present (e.g. in CI, sandboxes
or recruiter demos). The schema is byte-compatible with the published
"Netflix Movies and TV Shows" dataset, so the cleaning pipeline behaves
identically when the real CSV is dropped into ``data/raw/``.

NOTE: in production, replace ``data/raw/netflix_titles.csv`` with the real
download from
https://www.kaggle.com/datasets/shivamb/netflix-shows
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from .helper_functions import RAW_DATA_DIR, safe_to_csv, setup_logger


_LOGGER = setup_logger("netflix_analytics.sample_data")


COUNTRIES = [
    "United States", "India", "United Kingdom", "Japan", "South Korea",
    "Canada", "France", "Spain", "Germany", "Mexico", "Brazil",
    "Australia", "Turkey", "Italy", "Argentina", "Egypt", "Nigeria",
    "Thailand", "Indonesia", "Philippines",
]

GENRES = [
    "Dramas", "International Movies", "Comedies", "Action & Adventure",
    "Documentaries", "Romantic Movies", "Thrillers", "Independent Movies",
    "Sci-Fi & Fantasy", "Horror Movies", "Kids' TV", "Anime Series",
    "Crime TV Shows", "Reality TV", "Stand-Up Comedy", "Music & Musicals",
    "Sports Movies", "Faith & Spirituality", "LGBTQ Movies", "Classic Movies",
]

RATINGS_MOVIE = ["G", "PG", "PG-13", "R", "NR", "TV-14", "TV-MA", "TV-PG"]
RATINGS_TV = ["TV-Y", "TV-Y7", "TV-G", "TV-PG", "TV-14", "TV-MA"]

DIRECTORS = [
    "Martin Scorsese", "Christopher Nolan", "Bong Joon-ho", "Anurag Kashyap",
    "Greta Gerwig", "Hayao Miyazaki", "Steven Spielberg", "Denis Villeneuve",
    "Quentin Tarantino", "Ava DuVernay", "Park Chan-wook", "Mira Nair",
    "Pedro Almodóvar", "Wes Anderson", "Sofia Coppola", "Spike Lee",
    "Alfonso Cuarón", "Jordan Peele", "Patty Jenkins", "Taika Waititi",
]

ACTORS = [
    "Leonardo DiCaprio", "Meryl Streep", "Shah Rukh Khan", "Priyanka Chopra",
    "Tom Hanks", "Scarlett Johansson", "Idris Elba", "Viola Davis",
    "Cillian Murphy", "Margot Robbie", "Song Kang-ho", "Zendaya",
    "Ryan Gosling", "Florence Pugh", "Pedro Pascal", "Aamir Khan",
    "Deepika Padukone", "Ali Fazal", "Awkwafina", "Jenna Ortega",
    "Henry Cavill", "Millie Bobby Brown", "Wagner Moura", "Diego Luna",
    "Adarsh Gourav", "Radhika Apte", "Manoj Bajpayee", "Rasika Dugal",
]

WORDS = [
    "Shadow", "Crown", "Empire", "Love", "Night", "Story", "Lost",
    "Game", "Last", "Hidden", "Secret", "Code", "Kingdom", "Voice",
    "Family", "Heart", "Soul", "Wild", "Ocean", "Fire", "Storm",
    "Light", "Dream", "Mirror", "Letter", "Friend",
]


def _random_title(rng: random.Random) -> str:
    n_words = rng.randint(1, 3)
    return " ".join(rng.choice(WORDS) for _ in range(n_words))


def _random_date_added(rng: random.Random) -> str | float:
    if rng.random() < 0.08:  # ~8% missing, like the real dataset
        return np.nan
    start = datetime(2008, 1, 1)
    end = datetime(2023, 12, 31)
    delta = (end - start).days
    dt = start + timedelta(days=rng.randint(0, delta))
    return dt.strftime("%B %d, %Y")


def _random_cast(rng: random.Random) -> str | float:
    if rng.random() < 0.10:
        return np.nan
    return ", ".join(rng.sample(ACTORS, k=rng.randint(2, 6)))


def _random_country(rng: random.Random) -> str | float:
    if rng.random() < 0.07:
        return np.nan
    return ", ".join(rng.sample(COUNTRIES, k=rng.randint(1, 3)))


def _random_genres(rng: random.Random) -> str:
    return ", ".join(rng.sample(GENRES, k=rng.randint(1, 3)))


def _random_director(rng: random.Random) -> str | float:
    if rng.random() < 0.30:
        return np.nan
    return rng.choice(DIRECTORS)


def _random_duration(content_type: str, rng: random.Random) -> str:
    if content_type == "Movie":
        return f"{rng.randint(40, 200)} min"
    return f"{rng.randint(1, 12)} Seasons" if rng.random() > 0.4 else "1 Season"


def _random_rating(content_type: str, rng: random.Random) -> str | float:
    pool = RATINGS_MOVIE if content_type == "Movie" else RATINGS_TV
    if rng.random() < 0.02:
        return np.nan
    return rng.choice(pool)


def generate_sample_dataset(n_rows: int = 1500, seed: int = 42) -> pd.DataFrame:
    """Build a synthetic Netflix-like DataFrame of ``n_rows`` titles."""
    rng = random.Random(seed)
    np.random.seed(seed)

    rows = []
    for i in range(1, n_rows + 1):
        content_type = "Movie" if rng.random() < 0.70 else "TV Show"
        release_year = int(np.clip(np.random.normal(loc=2015, scale=6), 1942, 2024))
        rows.append(
            {
                "show_id": f"s{i}",
                "type": content_type,
                "title": _random_title(rng),
                "director": _random_director(rng),
                "cast": _random_cast(rng),
                "country": _random_country(rng),
                "date_added": _random_date_added(rng),
                "release_year": release_year,
                "rating": _random_rating(content_type, rng),
                "duration": _random_duration(content_type, rng),
                "listed_in": _random_genres(rng),
                "description": f"A {content_type.lower()} from {release_year}.",
            }
        )

    df = pd.DataFrame(rows)

    # Inject a handful of duplicates and whitespace anomalies to exercise the
    # cleaning pipeline.
    dups = df.sample(n=min(15, len(df)), random_state=seed)
    df = pd.concat([df, dups], ignore_index=True)
    df.loc[df.sample(5, random_state=seed).index, "title"] = (
        "  " + df.loc[df.sample(5, random_state=seed).index, "title"] + "  "
    )
    return df


def write_sample_dataset(path: Path | None = None, n_rows: int = 1500) -> Path:
    """Materialize a sample dataset to ``data/raw/netflix_titles.csv``."""
    target = Path(path or (RAW_DATA_DIR / "netflix_titles.csv"))
    df = generate_sample_dataset(n_rows=n_rows)
    safe_to_csv(df, target)
    _LOGGER.info("Wrote %d sample rows to %s", len(df), target)
    return target


if __name__ == "__main__":  # pragma: no cover
    write_sample_dataset()
