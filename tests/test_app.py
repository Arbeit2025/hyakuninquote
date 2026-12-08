# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as hq


def test_poem_count_and_numbering():
    assert len(hq.POEMS) == 100
    assert [p["n"] for p in hq.POEMS] == list(range(1, 101))
    for p in hq.POEMS:
        assert p["poet"].strip()
        assert p["upper"].strip() and p["lower"].strip()
        assert p["upper_reading"].strip() and p["lower_reading"].strip()


def test_poets_unique():
    assert len({p["poet"] for p in hq.POEMS}) == 100


def test_famous_poems_text():
    assert hq.BY_NUMBER[1]["poet"] == "天智天皇"
    assert "かりほの庵の" in hq.BY_NUMBER[1]["upper"]
    assert "露にぬれつつ" in hq.BY_NUMBER[1]["lower"]
    assert hq.BY_NUMBER[9]["poet"] == "小野小町"
    assert "花の色は" in hq.BY_NUMBER[9]["upper"]
    assert hq.BY_NUMBER[17]["poet"] == "在原業平朝臣"
    assert "ちはやぶる" in hq.BY_NUMBER[17]["upper"]
    assert hq.BY_NUMBER[97]["poet"] == "権中納言定家"
    assert hq.BY_NUMBER[100]["poet"] == "順徳院"
    assert "百敷や" in hq.BY_NUMBER[100]["upper"]


def test_quote_text_format():
    q = hq.quote_text(hq.BY_NUMBER[1])
    assert q.startswith("小倉百人一首 第1番")
    assert "天智天皇" in q
    assert "出典：小倉百人一首" in q


def test_search_poems():
    assert [p["n"] for p in hq.search_poems("小野小町")] == [9]
    assert 17 in [p["n"] for p in hq.search_poems("ちはやぶる")]
    assert [p["n"] for p in hq.search_poems("100")] == [100]
    assert hq.search_poems("") == []


def test_pages():
    c = hq.app.test_client()
    assert c.get("/healthz").get_json() == {"status": "ok"}
    assert c.get("/").status_code == 200
    assert c.get("/poem/1").status_code == 200
    assert c.get("/poem/100").status_code == 200
    assert c.get("/poem/999").status_code == 302
    body = c.get("/all").get_data(as_text=True)
    assert "第100番" in body and "順徳院" in body


def test_search_and_api():
    c = hq.app.test_client()
    body = c.get("/search", query_string={"q": "小野小町"}).get_data(as_text=True)
    assert "花の色は" in body
    data = c.get("/api/poem/17").get_json()
    assert data["number"] == 17 and data["poet"] == "在原業平朝臣"
    assert "ちはやぶる" in data["quote"]
    assert c.get("/api/poem/999").status_code == 404
    rnd = c.get("/api/random").get_json()
    assert 1 <= rnd["number"] <= 100
    found = c.get("/api/search", query_string={"q": "定家"}).get_json()
    assert [r["number"] for r in found["results"]] == [97]


def test_script_not_escaped():
    # 引用コピーJSがHTMLエスケープされず、そのまま実行可能な形で配信されること
    c = hq.app.test_client()
    body = c.get("/").get_data(as_text=True)
    assert "execCommand('copy')" in body
    assert "&#39;" not in body.split("<script>")[1].split("</script>")[0]
