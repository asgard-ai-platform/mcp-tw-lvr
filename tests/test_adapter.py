"""Unit tests for lvr.adapter — pure functions, no network."""

import pytest

from lvr.adapter import normalize


# ---------------------------------------------------------------------------
# Fixtures: real sample records captured from a live discovery run.
# Keeping them inline (vs. JSON files) makes the test self-documenting.
# ---------------------------------------------------------------------------


_BIZ_SAMPLE = {
    "AA11": "商",
    "a": "鹽埕區大義街０１１３號十五樓之１",
    "b": "住宅大樓(11層含以上有電梯)",
    "bn": "國聯美河棧",
    "bs": "43.81%",
    "city": "E",
    "town": "E01",
    "e": "114/12/01",
    "el": "有",
    "f": "十五層,見其他登記事項/十五層",
    "j": "1",
    "k": "1",
    "l": "3",
    "lat": 22.6224812458311,
    "lon": 120.28656497827015,
    "m": "有",
    "p": "398,469",
    "tp": "21,200,000",
    "pu": "住家用",
    "s": "53.20",
    "t": "房地(土地+建物)+車位",
    "v": "3房2廳2衛",
    "note": "親友、員工、共有人或其他特殊關係間之交易;",
    # purely-internal fields that should be dropped:
    "pimg": "bt_05.png",
    "gmk": "N",
    "commid": "/SWWe0WpVxChLU9k2G1NrO7aOgWSX0o4sQEsS7jo4Gs=",
    "sq": "/SWWe0WpVxChLU9k2G1NrO7aOgWSX0o4sQEsS7jo4Gs=",
    "type": "Biz",
    "msg": "總價/總面積",
    "unit": "2",
    "punit": "1",
    "tunit": "1",
}


_RENT_SAMPLE = {
    "a": "鹽埕區光榮街１０巷１２號",
    "b": "公寓(5樓含以下無電梯)",
    "city": "E",
    "e": "114/12/02",
    "el": "無",
    "f": "一層/五層",
    "fn": "冷氣、熱水器、電視機、冰箱",
    "j": "2",
    "k": "0",
    "l": "0",
    "lat": 22.61987844927375,
    "lon": 120.28409792816083,
    "m": "無",
    "p": "588",
    "tp": "8,000",
    "pu": "公寓",
    "rperiod": "1150101~1151231",
    "rserviec": "一般包租",
    "rtype": "分租套房",
    "s": "13.56",
    "t": "租賃房屋",
    "v": "2房2衛",
    # rent doesn't have a town field in the live samples — verify
    # the adapter still produces the key with an empty value.
}


_PRESALE_SAMPLE = {
    "a": "中正區愛國里愛國西路48巷12之1號",
    "b": "華廈(10層含以下有電梯)",
    "bn": "明袖寓",
    "bu": "C-09棟0號",
    "city": "A",
    "town": "A03",
    "cp": "180",
    "e": "114/12/08",
    "f": "9/9",
    "ma": "鋼筋混凝土造",
    "lat": 25.036398065577064,
    "lon": 121.50729805630841,
    "p": "1,310,817",
    "tp": "36,000,000",
    "pu": "住家用",
    "s": "28.94",
    "t": "房地(土地+建物)+車位",
    "v": "2房1廳1衛",
}


_SALEREMARK_SAMPLE = {
    "AA11": "住宅區",
    "addr": "萬華區西園路二段261巷12弄35號共9筆",
    "apply": "峰禾建設開發股份有限公司",
    "applydate": "1100706",
    "city": "A",
    "town": "A05",
    "e": "1130520~1140630",
    "house": "56",
    "lat": 25.02458575708188,
    "ldate": "1100512",
    "license": "110建字第0116號",
    "lon": 121.49223795261207,
    "ma": "鋼筋混凝土造",
    "mark": "台新建築經理股份有限公司",
    "name": "萬大境",
    "s": "1100526~1111031,案前作業開始",
    # internal fields to drop:
    "pimg": "build_case.png",
    "id": "G2A011007060002",
    "subid": "03",
    "sn": 0,
}


# ---------------------------------------------------------------------------
# normalize() — happy paths
# ---------------------------------------------------------------------------


def test_normalize_biz_renames_core_fields():
    [out] = normalize([_BIZ_SAMPLE], "biz")
    assert out["address"] == "鹽埕區大義街０１１３號十五樓之１"
    assert out["total_price"] == "21,200,000"
    assert out["unit_price"] == "398,469"
    assert out["building_name"] == "國聯美河棧"
    assert out["layout"] == "3房2廳2衛"
    assert out["transaction_date"] == "114/12/01"
    assert out["latitude"] == pytest.approx(22.6224812458311)


def test_normalize_biz_drops_internal_fields():
    [out] = normalize([_BIZ_SAMPLE], "biz")
    for forbidden in ("pimg", "gmk", "commid", "sq", "type", "msg", "unit"):
        assert forbidden not in out


def test_normalize_rent_includes_rental_specific_fields():
    [out] = normalize([_RENT_SAMPLE], "rent")
    assert out["rental_period"] == "1150101~1151231"
    assert out["rental_type"] == "分租套房"
    assert out["rental_service"] == "一般包租"  # upstream typo "rserviec" handled
    assert out["furniture"] == "冷氣、熱水器、電視機、冰箱"


def test_normalize_rent_missing_field_becomes_empty_string():
    """Schema stability: keys in the mapping always exist in the output."""
    [out] = normalize([_RENT_SAMPLE], "rent")
    # _RENT_SAMPLE has no "town" key — adapter should still surface town_code as ""
    assert out["town_code"] == ""


def test_normalize_presale_includes_presale_specific_fields():
    [out] = normalize([_PRESALE_SAMPLE], "presale")
    assert out["building_unit"] == "C-09棟0號"
    assert out["construction_type"] == "鋼筋混凝土造"
    assert out["carpark_price"] == "180"
    assert out["address"] == "中正區愛國里愛國西路48巷12之1號"
    assert out["total_price"] == "36,000,000"


def test_normalize_saleremark_uses_project_schema():
    [out] = normalize([_SALEREMARK_SAMPLE], "saleremark")
    assert out["project_name"] == "萬大境"
    assert out["address"] == "萬華區西園路二段261巷12弄35號共9筆"
    assert out["applicant_company"] == "峰禾建設開發股份有限公司"
    assert out["license_number"] == "110建字第0116號"
    assert out["license_date"] == "1100512"
    assert out["sales_period"] == "1130520~1140630"
    assert out["zone_type"] == "住宅區"
    # saleremark has no "address" field in raw — its address lives under "addr".
    # And it doesn't have transaction-record fields like total_price.
    assert "total_price" not in out
    assert "layout" not in out


def test_normalize_saleremark_drops_internal_fields():
    [out] = normalize([_SALEREMARK_SAMPLE], "saleremark")
    for forbidden in ("pimg", "id", "subid", "sn"):
        assert forbidden not in out


# ---------------------------------------------------------------------------
# normalize() — edge cases
# ---------------------------------------------------------------------------


def test_normalize_empty_list_returns_empty_list():
    assert normalize([], "biz") == []


def test_normalize_preserves_order():
    records = [
        {**_BIZ_SAMPLE, "a": "first"},
        {**_BIZ_SAMPLE, "a": "second"},
        {**_BIZ_SAMPLE, "a": "third"},
    ]
    out = normalize(records, "biz")
    assert [r["address"] for r in out] == ["first", "second", "third"]


def test_normalize_unknown_query_type_raises():
    with pytest.raises(ValueError, match="Unknown query_type"):
        normalize([_BIZ_SAMPLE], "bogus")  # type: ignore[arg-type]


def test_normalize_does_not_mutate_input():
    records = [dict(_BIZ_SAMPLE)]
    snapshot = dict(records[0])
    normalize(records, "biz")
    assert records[0] == snapshot
