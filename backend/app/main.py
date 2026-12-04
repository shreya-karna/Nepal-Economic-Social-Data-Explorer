import csv
import io
import os

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import data as d

app = FastAPI(title="Nepal Economic & Social Data Explorer API", version="1.0.0")

origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _parse_ids(ids: str) -> list[str]:
    wanted = [item.strip() for item in ids.split(",") if item.strip()]
    if not wanted or len(wanted) > 4:
        raise HTTPException(400, "Provide between 1 and 4 indicator ids")
    if len(wanted) != len(set(wanted)):
        raise HTTPException(400, "Duplicate indicator ids are not allowed")
    return wanted


def _payload(meta, df, indicator_id, start, end):
    if indicator_id not in meta:
        raise HTTPException(404, f"Unknown indicator '{indicator_id}'")
    try:
        observations, missing_count = d.observations(df, indicator_id, start, end)
    except d.DataError as error:
        raise HTTPException(400, str(error)) from error
    indicator = meta[indicator_id]
    return {
        "id": indicator_id,
        **indicator,
        "observations": observations,
        "missing_count": missing_count,
        "summary": d.summarize(observations, indicator["unit"]),
    }


@app.get("/")
def root():
    return {"name": "Nepal Data Explorer API", "docs": "/docs", "health": "/api/health"}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/indicators")
def list_indicators():
    meta, df, retrieved = d.load()
    return {
        "retrieved": retrieved,
        "years": d.years_available(df),
        "indicators": [{"id": key, **value} for key, value in meta.items()],
    }


@app.get("/api/indicators/{iid}")
def get_indicator(iid: str, start_year: int | None = None, end_year: int | None = None):
    meta, df, retrieved = d.load()
    return {**_payload(meta, df, iid, start_year, end_year), "retrieved": retrieved}


@app.get("/api/compare")
def compare(
    ids: str = Query(..., min_length=1, description="Comma-separated indicator ids, max 4"),
    start_year: int | None = None,
    end_year: int | None = None,
):
    meta, df, retrieved = d.load()
    wanted = _parse_ids(ids)
    return {
        "retrieved": retrieved,
        "indicators": [_payload(meta, df, indicator_id, start_year, end_year) for indicator_id in wanted],
    }


@app.get("/api/export.csv")
def export_csv(
    ids: str = Query(..., min_length=1),
    start_year: int | None = None,
    end_year: int | None = None,
):
    meta, df, _ = d.load()
    wanted = _parse_ids(ids)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["indicator", "unit", "period", "value", "confidence", "publisher", "source_url"])
    for indicator_id in wanted:
        payload = _payload(meta, df, indicator_id, start_year, end_year)
        for observation in payload["observations"]:
            writer.writerow([
                payload["name"],
                payload["unit"],
                observation["period"],
                observation["value"],
                observation["confidence"],
                payload["publisher"],
                payload["url"],
            ])
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=nepal-indicators.csv"},
    )
