"""Adapt raw QueryPrice API records to friendlier dict shapes.

The government portal's `SERVICE/QueryPrice` endpoint uses cryptic
single-letter keys (`a` for address, `tp` for total price, etc.) that
are hard for downstream LLM consumers to reason about. This module
provides a pure-function `normalize()` that maps each record to a dict
with descriptive English keys, dropping fields that are purely internal
to the portal's UI (image filenames, encrypted IDs, unit indicators).

Each `query_type` gets its own mapping because the schemas genuinely
differ — `biz` / `rent` / `presale` are transaction records (similar
shape with type-specific extras), while `saleremark` is a project
listing with an entirely separate schema.

The adapter is intentionally non-destructive:

- Keys not in the mapping are dropped, so the output stays focused.
- Mapped keys are always present in the output (with `""` if absent
  from input) so downstream code can rely on a stable schema per type.
- Values are passed through verbatim — no number parsing, no date
  conversion. LLMs handle "21,200,000" and "114/12/01" fine, and
  parsing risks losing information.
"""

from __future__ import annotations

from typing import Mapping

from lvr.scrape import QueryType


# ---------------------------------------------------------------------------
# Field mappings
# ---------------------------------------------------------------------------

# Fields shared across biz / rent / presale (transaction records).
_TRANSACTION_BASE: Mapping[str, str] = {
    "a": "address",
    "b": "building_type",
    "bn": "building_name",
    "bs": "main_building_ratio",
    "city": "city_code",
    "town": "town_code",
    "e": "transaction_date",       # 民國 e.g. "114/12/01"
    "f": "floor",
    "j": "bedrooms",
    "k": "living_rooms",
    "l": "bathrooms",
    "v": "layout",                 # e.g. "3房2廳2衛"
    "lat": "latitude",
    "lon": "longitude",
    "m": "has_management",
    "el": "has_elevator",
    "p": "unit_price",             # 元/坪
    "tp": "total_price",           # 元
    "pu": "usage",
    "s": "area",                   # 坪
    "t": "transaction_object",
    "note": "note",
}

_BIZ_FIELDS: Mapping[str, str] = {
    **_TRANSACTION_BASE,
}

_RENT_FIELDS: Mapping[str, str] = {
    **_TRANSACTION_BASE,
    "rperiod": "rental_period",     # e.g. "1150101~1151231"
    "rtype": "rental_type",         # e.g. "分租套房"
    "rserviec": "rental_service",   # NB: typo in upstream API ("rserviec")
    "fn": "furniture",              # e.g. "冷氣、熱水器、電視機、冰箱"
}

_PRESALE_FIELDS: Mapping[str, str] = {
    **_TRANSACTION_BASE,
    "bu": "building_unit",          # e.g. "C-09棟0號"
    "ma": "construction_type",      # e.g. "鋼筋混凝土造"
    "cp": "carpark_price",
}

# saleremark (預售屋建案) is a *project listing*, not a transaction.
# Its schema is almost entirely disjoint from the transaction shapes.
_SALEREMARK_FIELDS: Mapping[str, str] = {
    "name": "project_name",
    "addr": "address",
    "apply": "applicant_company",
    "applydate": "apply_date",       # 民國 e.g. "1100706"
    "license": "license_number",
    "ldate": "license_date",
    "house": "house_count",
    "ma": "construction_type",
    "mark": "performance_guarantee",
    "e": "sales_period",             # e.g. "1130520~1140630"
    "s": "schedule",
    "AA11": "zone_type",
    "city": "city_code",
    "town": "town_code",
    "lat": "latitude",
    "lon": "longitude",
}


_MAPPING_BY_TYPE: dict[QueryType, Mapping[str, str]] = {
    "biz": _BIZ_FIELDS,
    "rent": _RENT_FIELDS,
    "presale": _PRESALE_FIELDS,
    "saleremark": _SALEREMARK_FIELDS,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def normalize(records: list[dict], query_type: QueryType) -> list[dict]:
    """Convert raw QueryPrice records into friendly-key dicts.

    Args:
        records: List of raw dicts as returned by `query_real_price`.
        query_type: One of "biz", "rent", "presale", "saleremark". Each
            gets its own field mapping because the upstream schemas
            differ.

    Returns:
        A new list of dicts. Each dict contains every key in the
        mapping for `query_type`, with values copied verbatim from the
        raw record (or `""` if the raw record didn't have that key).
        Keys not in the mapping are dropped.

    Raises:
        ValueError: If `query_type` is not one of the four known values.
    """
    if query_type not in _MAPPING_BY_TYPE:
        raise ValueError(
            f"Unknown query_type {query_type!r}; "
            f"expected one of {sorted(_MAPPING_BY_TYPE)}"
        )
    mapping = _MAPPING_BY_TYPE[query_type]
    return [_normalize_one(r, mapping) for r in records]


def _normalize_one(record: dict, mapping: Mapping[str, str]) -> dict:
    return {friendly: record.get(raw, "") for raw, friendly in mapping.items()}
