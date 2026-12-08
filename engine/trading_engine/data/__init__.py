"""Ingest, validation, storage and live recording of market data.

Raw files stay in `data/raw/`; a day only reaches `data/{source}/{market}/{symbol}/{stream}/` as
Parquet after it passes validation, and only then is it recorded in that folder's manifest.
"""
