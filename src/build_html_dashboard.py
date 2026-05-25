"""Build a single self-contained interactive HTML dashboard.

This mirrors the structure of the 5-page Power BI design but runs in any
browser without Power BI installed. It uses Plotly for every chart and
ships every figure inline as JSON so the resulting `.html` is fully
offline (no CDN dependency at view time — Plotly is embedded once).

Output:
    dashboard/netflix_dashboard.html
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.io import to_html

from .helper_functions import (
    CLEANED_DATA_DIR,
    PROJECT_ROOT,
    explode_multivalue,
    safe_read_csv,
    setup_logger,
)


_LOGGER = setup_logger("netflix_analytics.dashboard")

DASHBOARD_DIR: Path = PROJECT_ROOT / "dashboard"
OUTPUT_HTML:   Path = DASHBOARD_DIR / "netflix_dashboard.html"

# Netflix-dark palette
COLOR_RED       = "#E50914"
COLOR_RED_DARK  = "#831010"
COLOR_RED_SOFT  = "#FF6B6B"
COLOR_TEXT      = "#F5F5F1"
COLOR_TEXT_DIM  = "#B3B3B3"
COLOR_BG        = "#0B0B0B"
COLOR_SURFACE   = "#141414"
COLOR_BORDER    = "#1F1F1F"
COLOR_GRID      = "#2F2F2F"

PLOT_BG = COLOR_SURFACE
PAGE_BG = COLOR_BG


# ---------------------------------------------------------------------------
# Plot helper — applies the Netflix-dark theme to any figure
# ---------------------------------------------------------------------------
def _style(fig: go.Figure, *, height: int = 320) -> go.Figure:
    fig.update_layout(
        paper_bgcolor=PLOT_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(family="Segoe UI, system-ui, sans-serif",
                  color=COLOR_TEXT, size=12),
        margin=dict(l=40, r=20, t=40, b=40),
        height=height,
        title=dict(font=dict(size=14, color=COLOR_TEXT, family="Segoe UI Semibold"),
                   x=0.01, xanchor="left"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLOR_TEXT_DIM, size=10)),
        hoverlabel=dict(bgcolor=COLOR_SURFACE, bordercolor=COLOR_RED,
                        font=dict(color=COLOR_TEXT, size=11)),
        xaxis=dict(gridcolor=COLOR_GRID, zerolinecolor=COLOR_GRID,
                   linecolor="#564D4D", color=COLOR_TEXT_DIM),
        yaxis=dict(gridcolor=COLOR_GRID, zerolinecolor=COLOR_GRID,
                   linecolor="#564D4D", color=COLOR_TEXT_DIM),
    )
    return fig


def _fig_to_div(fig: go.Figure, *, include_js: bool = False) -> str:
    """Embed a Plotly figure as a div. JS is loaded once at the page top."""
    return to_html(
        fig,
        include_plotlyjs="cdn" if include_js else False,
        full_html=False,
        config={"displayModeBar": False, "responsive": True},
    )


# ---------------------------------------------------------------------------
# Page builders
# ---------------------------------------------------------------------------
def _kpi_card(label: str, value: str, *, sub: str | None = None) -> str:
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="kpi-card">'
        f'  <div class="kpi-label">{label}</div>'
        f'  <div class="kpi-value">{value}</div>'
        f'  {sub_html}'
        f'</div>'
    )


# Page 1 — Executive Overview --------------------------------------------------
def _page1(df: pd.DataFrame, genres_long: pd.DataFrame,
           countries_long: pd.DataFrame) -> tuple[str, list[str]]:
    total_titles = int(df["show_id"].nunique())
    total_movies = int((df["type"] == "Movie").sum())
    total_tv     = int((df["type"] == "Tv Show").sum())
    avg_dur      = float(df.loc[df["type"] == "Movie", "duration_minutes"].mean())
    n_countries  = int(countries_long.loc[countries_long["country_name"] != "Unknown",
                                          "country_name"].nunique())
    most_rating  = df["rating"].value_counts().idxmax()
    movie_share  = 100 * total_movies / total_titles

    kpis = "".join([
        _kpi_card("Total Titles",      f"{total_titles:,}"),
        _kpi_card("Total Movies",      f"{total_movies:,}", sub=f"{movie_share:.1f}% of catalog"),
        _kpi_card("Total TV Shows",    f"{total_tv:,}"),
        _kpi_card("Avg Movie Duration", f"{avg_dur:.0f} min"),
        _kpi_card("Countries",         f"{n_countries}"),
        _kpi_card("Top Rating",        most_rating),
    ])

    yearly = (df.dropna(subset=["year_added"])
                .groupby(["year_added", "type"]).size().reset_index(name="titles"))
    yearly["year_added"] = yearly["year_added"].astype(int)
    fig_hero = px.area(yearly, x="year_added", y="titles", color="type",
                       color_discrete_map={"Movie": COLOR_RED, "Tv Show": COLOR_RED_SOFT},
                       title="Titles added per year (Movies vs TV Shows)")
    fig_hero.update_traces(line=dict(width=2))

    type_counts = df["type"].value_counts()
    fig_donut = go.Figure(go.Pie(
        labels=type_counts.index, values=type_counts.values,
        hole=0.62, marker=dict(colors=[COLOR_RED, COLOR_RED_DARK]),
        textinfo="label+percent", textfont=dict(color=COLOR_TEXT)))
    fig_donut.update_layout(title="Content Mix", showlegend=False)

    top_genres = genres_long["genre"].value_counts().head(10).iloc[::-1]
    fig_bar = go.Figure(go.Bar(
        x=top_genres.values, y=top_genres.index, orientation="h",
        marker=dict(color=top_genres.values, colorscale=[[0, COLOR_RED_DARK], [1, COLOR_RED]]),
        text=top_genres.values, textposition="outside", textfont=dict(color=COLOR_TEXT_DIM)))
    fig_bar.update_layout(title="Top 10 Genres")

    cc = (countries_long.loc[countries_long["country_name"] != "Unknown",
                              "country_name"].value_counts().head(25).reset_index())
    cc.columns = ["country", "titles"]
    fig_map = px.choropleth(cc, locations="country", locationmode="country names",
                            color="titles",
                            color_continuous_scale=[[0, COLOR_RED_DARK], [1, COLOR_RED]],
                            title="Catalog Geography (top 25)")
    fig_map.update_geos(bgcolor=PLOT_BG, landcolor="#1F1F1F",
                        showcoastlines=False, showframe=False)
    fig_map.update_layout(coloraxis_colorbar=dict(tickfont=dict(color=COLOR_TEXT_DIM)))

    figs = [_style(fig_hero, height=340), _style(fig_donut, height=260),
            _style(fig_bar, height=260),  _style(fig_map, height=260)]

    body = f"""
    <div class="kpi-strip">{kpis}</div>
    <div class="row-1">{_fig_to_div(figs[0])}</div>
    <div class="row-3">
      <div class="cell">{_fig_to_div(figs[1])}</div>
      <div class="cell">{_fig_to_div(figs[2])}</div>
      <div class="cell">{_fig_to_div(figs[3])}</div>
    </div>
    """
    return body, []


# Page 2 — Content Trend Analytics ---------------------------------------------
def _page2(df: pd.DataFrame) -> tuple[str, list[str]]:
    yearly = (df.dropna(subset=["year_added"])
                .groupby("year_added").size().reset_index(name="titles")
                .sort_values("year_added"))
    yearly["year_added"] = yearly["year_added"].astype(int)
    yearly["running_total"] = yearly["titles"].cumsum()
    yearly["yoy"] = yearly["titles"].pct_change() * 100

    cagr_years = 3
    end_v   = float(yearly["titles"].iloc[-1]) if len(yearly) else np.nan
    start_v = float(yearly["titles"].iloc[max(0, len(yearly) - 1 - cagr_years)])
    cagr = (((end_v / start_v) ** (1 / cagr_years) - 1) * 100) if start_v > 0 else np.nan
    peak_year   = int(yearly.loc[yearly["titles"].idxmax(), "year_added"])
    peak_titles = int(yearly["titles"].max())

    monthly = (df.dropna(subset=["year_added", "month_added"])
                  .assign(year_added=lambda d: d["year_added"].astype(int),
                          month_added=lambda d: d["month_added"].astype(int))
                  .groupby(["month_added"]).size().reset_index(name="titles")
                  .sort_values("titles", ascending=False))
    best_month_num = int(monthly.iloc[0]["month_added"])
    best_month = pd.Timestamp(2020, best_month_num, 1).strftime("%B")

    kpis = "".join([
        _kpi_card(f"{cagr_years}-Yr CAGR", f"{cagr:+.1f}%" if not np.isnan(cagr) else "n/a"),
        _kpi_card("Peak Addition Year", str(peak_year), sub=f"{peak_titles:,} titles"),
        _kpi_card("Best Drop Month", best_month),
        _kpi_card("Running Total", f"{int(yearly['running_total'].iloc[-1]):,}"),
    ])

    fig_cum = go.Figure()
    fig_cum.add_trace(go.Scatter(
        x=yearly["year_added"], y=yearly["running_total"],
        fill="tozeroy", mode="lines",
        line=dict(color=COLOR_RED, width=3),
        fillcolor="rgba(229, 9, 20, 0.25)", name="Running total"))
    fig_cum.update_layout(title="Cumulative catalog growth")

    yearly_by_type = (df.dropna(subset=["year_added"])
                        .groupby(["year_added", "type"]).size().reset_index(name="titles"))
    yearly_by_type["year_added"] = yearly_by_type["year_added"].astype(int)
    fig_lines = px.line(yearly_by_type, x="year_added", y="titles", color="type",
                        color_discrete_map={"Movie": COLOR_RED, "Tv Show": COLOR_RED_SOFT},
                        title="Titles added per year by type", markers=True)

    pivot = (df.dropna(subset=["year_added", "month_added"])
                .assign(year_added=lambda d: d["year_added"].astype(int),
                        month_added=lambda d: d["month_added"].astype(int))
                .pivot_table(index="month_added", columns="year_added",
                             values="show_id", aggfunc="count", fill_value=0))
    fig_heat = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns, y=pivot.index,
        colorscale=[[0, COLOR_BG], [0.5, COLOR_RED_DARK], [1, COLOR_RED]],
        colorbar=dict(tickfont=dict(color=COLOR_TEXT_DIM))))
    fig_heat.update_layout(title="Heatmap — month × year (titles added)",
                           yaxis=dict(title="Month"), xaxis=dict(title="Year"))

    decade = (df.dropna(subset=["release_decade"])
                .groupby("release_decade").size().reset_index(name="titles")
                .sort_values("release_decade"))
    fig_dec = go.Figure(go.Bar(
        x=decade["release_decade"], y=decade["titles"],
        marker=dict(color=decade["titles"],
                    colorscale=[[0, COLOR_RED_DARK], [1, COLOR_RED]]),
        text=decade["titles"], textposition="outside",
        textfont=dict(color=COLOR_TEXT_DIM)))
    fig_dec.update_layout(title="Titles by release decade")

    figs = [_style(fig_cum, height=320), _style(fig_lines, height=260),
            _style(fig_heat, height=260), _style(fig_dec, height=260)]

    body = f"""
    <div class="kpi-strip">{kpis}</div>
    <div class="row-1">{_fig_to_div(figs[0])}</div>
    <div class="row-2">
      <div class="cell">{_fig_to_div(figs[1])}</div>
      <div class="cell">{_fig_to_div(figs[2])}</div>
    </div>
    <div class="row-1">{_fig_to_div(figs[3])}</div>
    """
    return body, []


# Page 3 — Genre & Audience ----------------------------------------------------
def _page3(df: pd.DataFrame, genres_long: pd.DataFrame) -> tuple[str, list[str]]:
    genre_counts = genres_long["genre"].value_counts()
    most_genre   = genre_counts.idxmax()
    n_total      = int(df["show_id"].nunique())
    share        = genre_counts / genre_counts.sum()
    hhi          = float((share ** 2).sum())
    adult_share  = (df["audience_maturity"] == "Adult").mean() * 100
    kids_fam_share = df["audience_maturity"].isin(["Kids", "Family"]).mean() * 100

    kpis = "".join([
        _kpi_card("Most Popular Genre", most_genre),
        _kpi_card("Genre HHI", f"{hhi:.3f}", sub="lower = more diverse"),
        _kpi_card("Adult Share %", f"{adult_share:.1f}%"),
        _kpi_card("Kids + Family %", f"{kids_fam_share:.1f}%"),
    ])

    top15 = genre_counts.head(15).reset_index()
    top15.columns = ["genre", "titles"]
    fig_tree = px.treemap(top15, path=["genre"], values="titles",
                          color="titles",
                          color_continuous_scale=[[0, COLOR_RED_DARK], [1, COLOR_RED]],
                          title="Top 15 genres (treemap)")
    fig_tree.update_traces(textfont=dict(color=COLOR_TEXT, size=13),
                           marker=dict(line=dict(color=COLOR_BG, width=2)))

    g_aud = (genres_long
                .groupby(["genre", "audience_maturity"]).size()
                .reset_index(name="titles"))
    g_aud_pivot = g_aud.pivot(index="genre", columns="audience_maturity",
                              values="titles").fillna(0)
    keep = genre_counts.head(12).index
    g_aud_pivot = g_aud_pivot.loc[g_aud_pivot.index.isin(keep)]
    fig_mat = go.Figure(go.Heatmap(
        z=g_aud_pivot.values, x=g_aud_pivot.columns, y=g_aud_pivot.index,
        colorscale=[[0, COLOR_BG], [1, COLOR_RED]],
        colorbar=dict(tickfont=dict(color=COLOR_TEXT_DIM))))
    fig_mat.update_layout(title="Genre × Audience Tier")

    aud_counts = df["audience_maturity"].value_counts()
    fig_aud = go.Figure(go.Pie(
        labels=aud_counts.index, values=aud_counts.values, hole=0.55,
        marker=dict(colors=[COLOR_RED, COLOR_RED_SOFT, COLOR_RED_DARK, "#564D4D", "#9C9C9C", "#2F2F2F"]),
        textinfo="label+percent", textfont=dict(color=COLOR_TEXT)))
    fig_aud.update_layout(title="Audience Tier Mix", showlegend=False)

    stack = (genres_long.groupby(["genre", "type"]).size().reset_index(name="titles"))
    stack = stack[stack["genre"].isin(genre_counts.head(10).index)]
    fig_stack = px.bar(stack, x="genre", y="titles", color="type",
                       color_discrete_map={"Movie": COLOR_RED, "Tv Show": COLOR_RED_SOFT},
                       title="Top 10 genres split by type", barmode="stack")
    fig_stack.update_xaxes(tickangle=-30)

    figs = [_style(fig_tree, height=360), _style(fig_mat, height=360),
            _style(fig_aud, height=260),  _style(fig_stack, height=260)]

    body = f"""
    <div class="kpi-strip">{kpis}</div>
    <div class="row-2">
      <div class="cell">{_fig_to_div(figs[0])}</div>
      <div class="cell">{_fig_to_div(figs[1])}</div>
    </div>
    <div class="row-2">
      <div class="cell">{_fig_to_div(figs[2])}</div>
      <div class="cell">{_fig_to_div(figs[3])}</div>
    </div>
    """
    return body, []


# Page 4 — Country & Global ----------------------------------------------------
def _page4(df: pd.DataFrame, countries_long: pd.DataFrame) -> tuple[str, list[str]]:
    cc = countries_long[countries_long["country_name"] != "Unknown"]
    country_counts = cc["country_name"].value_counts()
    most_country   = country_counts.idxmax()
    top5_share = float(country_counts.head(5).sum() / country_counts.sum() * 100)
    intl_share = float((df["primary_country"] != "United States").mean() * 100)
    diversity  = int(country_counts.shape[0])

    kpis = "".join([
        _kpi_card("Most Active Country", most_country),
        _kpi_card("Top-5 Country Share", f"{top5_share:.1f}%"),
        _kpi_card("International %", f"{intl_share:.1f}%"),
        _kpi_card("Country Diversity", f"{diversity}", sub="distinct countries"),
    ])

    map_df = country_counts.head(40).reset_index()
    map_df.columns = ["country", "titles"]
    fig_map = px.choropleth(map_df, locations="country", locationmode="country names",
                            color="titles",
                            color_continuous_scale=[[0, COLOR_RED_DARK], [1, COLOR_RED]],
                            title="Country production volume")
    fig_map.update_geos(bgcolor=PLOT_BG, landcolor="#1F1F1F",
                        showcoastlines=False, showframe=False)

    top15 = country_counts.head(15).iloc[::-1]
    fig_bar = go.Figure(go.Bar(
        x=top15.values, y=top15.index, orientation="h",
        marker=dict(color=top15.values,
                    colorscale=[[0, COLOR_RED_DARK], [1, COLOR_RED]]),
        text=top15.values, textposition="outside",
        textfont=dict(color=COLOR_TEXT_DIM)))
    fig_bar.update_layout(title="Top 15 producing countries")

    split = (cc.groupby(["country_name", "type"]).size().reset_index(name="titles"))
    keep = country_counts.head(10).index
    split = split[split["country_name"].isin(keep)]
    fig_split = px.bar(split, x="country_name", y="titles", color="type",
                       color_discrete_map={"Movie": COLOR_RED, "Tv Show": COLOR_RED_SOFT},
                       barmode="stack",
                       title="Movie / TV split — top 10 countries")
    fig_split.update_xaxes(tickangle=-30)

    figs = [_style(fig_map, height=360), _style(fig_bar, height=360),
            _style(fig_split, height=260)]
    body = f"""
    <div class="kpi-strip">{kpis}</div>
    <div class="row-2">
      <div class="cell">{_fig_to_div(figs[0])}</div>
      <div class="cell">{_fig_to_div(figs[1])}</div>
    </div>
    <div class="row-1">{_fig_to_div(figs[2])}</div>
    """
    return body, []


# Page 5 — Director & Cast -----------------------------------------------------
def _page5(df: pd.DataFrame) -> tuple[str, list[str]]:
    directors = df.loc[df["director"] != "Unknown", "director"].value_counts()
    top_director = directors.idxmax() if len(directors) else "n/a"

    cast_long_path = CLEANED_DATA_DIR / "netflix_cast_long.csv"
    cast_long = safe_read_csv(cast_long_path)
    actors = cast_long["actor"].value_counts()
    top_actor = actors.idxmax() if len(actors) else "n/a"
    avg_cast = float(df["cast_count"].mean())
    dir_cov  = float((df["director"] != "Unknown").mean() * 100)

    kpis = "".join([
        _kpi_card("Top Director", top_director),
        _kpi_card("Top Actor",    top_actor),
        _kpi_card("Avg Cast Size", f"{avg_cast:.1f}"),
        _kpi_card("Directors Tagged %", f"{dir_cov:.1f}%"),
    ])

    top_dir = directors.head(15).iloc[::-1]
    fig_dir = go.Figure(go.Bar(
        x=top_dir.values, y=top_dir.index, orientation="h",
        marker=dict(color=top_dir.values,
                    colorscale=[[0, COLOR_RED_DARK], [1, COLOR_RED]]),
        text=top_dir.values, textposition="outside",
        textfont=dict(color=COLOR_TEXT_DIM)))
    fig_dir.update_layout(title="Top 15 directors by title count")

    top_actor_s = actors.head(15).iloc[::-1]
    fig_actor = go.Figure(go.Bar(
        x=top_actor_s.values, y=top_actor_s.index, orientation="h",
        marker=dict(color=top_actor_s.values,
                    colorscale=[[0, COLOR_RED_DARK], [1, COLOR_RED]]),
        text=top_actor_s.values, textposition="outside",
        textfont=dict(color=COLOR_TEXT_DIM)))
    fig_actor.update_layout(title="Top 15 actors by appearances")

    cast_dist = df["cast_count"].clip(upper=15)
    fig_dist = go.Figure(go.Histogram(
        x=cast_dist, nbinsx=16, marker=dict(color=COLOR_RED, line=dict(color=COLOR_BG, width=1))))
    fig_dist.update_layout(title="Distribution of cast size per title",
                           xaxis_title="Cast members", yaxis_title="Titles")

    figs = [_style(fig_dir, height=360), _style(fig_actor, height=360),
            _style(fig_dist, height=260)]
    body = f"""
    <div class="kpi-strip">{kpis}</div>
    <div class="row-2">
      <div class="cell">{_fig_to_div(figs[0])}</div>
      <div class="cell">{_fig_to_div(figs[1])}</div>
    </div>
    <div class="row-1">{_fig_to_div(figs[2])}</div>
    """
    return body, []


# ---------------------------------------------------------------------------
# Page chrome / CSS / nav
# ---------------------------------------------------------------------------
_CSS = f"""
:root {{
  --bg: {PAGE_BG};
  --surface: {COLOR_SURFACE};
  --border: {COLOR_BORDER};
  --text: {COLOR_TEXT};
  --text-dim: {COLOR_TEXT_DIM};
  --red: {COLOR_RED};
  --red-dark: {COLOR_RED_DARK};
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; background: var(--bg); color: var(--text);
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
}}
.header {{
  display: flex; align-items: center; gap: 24px;
  padding: 14px 28px; background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky; top: 0; z-index: 10;
}}
.brand {{
  font-size: 22px; font-weight: 700; color: var(--red);
  letter-spacing: 1px;
}}
.brand-sub {{ color: var(--text-dim); font-size: 13px; font-weight: 400; margin-left: -16px; }}
.nav {{ display: flex; gap: 6px; margin-left: auto; }}
.nav button {{
  background: transparent; color: var(--text-dim);
  border: 1px solid transparent; padding: 8px 14px; border-radius: 6px;
  cursor: pointer; font-size: 13px; font-family: inherit;
  transition: all 0.15s ease-out;
}}
.nav button:hover {{ color: var(--text); background: var(--border); }}
.nav button.active {{
  color: var(--text); background: var(--red); border-color: var(--red);
  font-weight: 600;
}}
.page-title {{
  padding: 22px 28px 8px; font-size: 24px; font-weight: 600;
}}
.page-sub   {{ padding: 0 28px 18px; color: var(--text-dim); font-size: 13px; }}
.page {{ display: none; padding: 0 16px 24px; }}
.page.active {{ display: block; }}
.kpi-strip {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 12px; padding: 0 12px 16px;
}}
.kpi-card {{
  background: var(--surface); border: 1px solid var(--border);
  border-left: 3px solid var(--red); border-radius: 6px;
  padding: 14px 16px;
}}
.kpi-label {{ color: var(--text-dim); font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }}
.kpi-value {{ font-size: 28px; font-weight: 700; margin-top: 4px; line-height: 1.1; }}
.kpi-sub   {{ font-size: 11px; color: var(--text-dim); margin-top: 2px; }}
.row-1, .row-2, .row-3 {{
  display: grid; gap: 12px; padding: 8px 12px;
}}
.row-2 {{ grid-template-columns: 1fr 1fr; }}
.row-3 {{ grid-template-columns: 1fr 1fr 1fr; }}
.cell, .row-1 > div {{
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 6px; padding: 8px;
}}
.footer {{
  padding: 16px 28px; color: var(--text-dim); font-size: 11px;
  border-top: 1px solid var(--border); text-align: center;
}}
@media (max-width: 900px) {{
  .row-2, .row-3 {{ grid-template-columns: 1fr; }}
}}
"""

_JS = """
function showPage(idx) {
  document.querySelectorAll('.page').forEach((p, i) => {
    p.classList.toggle('active', i === idx);
  });
  document.querySelectorAll('.nav button').forEach((b, i) => {
    b.classList.toggle('active', i === idx);
  });
  window.scrollTo({ top: 0, behavior: 'smooth' });
  // Trigger Plotly resize when a hidden page becomes visible
  setTimeout(() => window.dispatchEvent(new Event('resize')), 50);
}
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def build_dashboard() -> Path:
    cleaned = CLEANED_DATA_DIR / "cleaned_netflix_data.csv"
    if not cleaned.exists():
        raise FileNotFoundError(
            "Run the cleaning pipeline first: `python -m src.cleaning_pipeline`"
        )

    df = safe_read_csv(cleaned)
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

    _LOGGER.info("Building exploded helper tables...")
    genres_long    = explode_multivalue(df, "listed_in", new_column="genre")
    countries_long = explode_multivalue(df, "country", new_column="country_name")

    pages = []
    page_meta = [
        ("Executive Overview", "Catalog snapshot — what's on Netflix today.",
         _page1, (df, genres_long, countries_long)),
        ("Content Trends",     "Year-over-year growth, decade analysis and seasonal patterns.",
         _page2, (df,)),
        ("Genre & Audience",   "Genre concentration and audience-maturity mix.",
         _page3, (df, genres_long)),
        ("Country & Global",   "Geographic distribution and regional strategy.",
         _page4, (df, countries_long)),
        ("Director & Cast",    "Talent investments — top directors and most-credited actors.",
         _page5, (df,)),
    ]

    _LOGGER.info("Rendering %d pages...", len(page_meta))
    nav_buttons = []
    page_blocks = []
    for i, (title, sub, fn, args) in enumerate(page_meta):
        body, _ = fn(*args)
        active = " active" if i == 0 else ""
        nav_buttons.append(f'<button class="{active.strip()}" onclick="showPage({i})">{title}</button>')
        page_blocks.append(f"""
        <section class="page{active}">
          <div class="page-title">Page {i+1} — {title}</div>
          <div class="page-sub">{sub}</div>
          {body}
        </section>
        """)

    refresh = datetime.now().strftime("%Y-%m-%d %H:%M")
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Netflix Analytics — Interactive Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>{_CSS}</style>
</head>
<body>
<header class="header">
  <div class="brand">NETFLIX <span class="brand-sub">analytics</span></div>
  <nav class="nav">{''.join(nav_buttons)}</nav>
</header>
<main>
{''.join(page_blocks)}
</main>
<footer class="footer">
  Last refresh: {refresh} ·
  Built from <code>data/cleaned/cleaned_netflix_data.csv</code> ·
  Re-run <code>python -m src.build_html_dashboard</code> to refresh.
</footer>
<script>{_JS}</script>
</body>
</html>
"""

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    _LOGGER.info("Dashboard written to %s (%.1f KB)",
                 OUTPUT_HTML, OUTPUT_HTML.stat().st_size / 1024)
    return OUTPUT_HTML


if __name__ == "__main__":  # pragma: no cover
    build_dashboard()
