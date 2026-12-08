# hyakuninquote

小倉百人一首の全100首から、歌を引いて引用・検索できるツール。

## 機能
- トップページでランダムに1首を表示
- 番号ページ（`/poem/<番号>`）・全100首ページ（`/all`）
- キーワード検索（歌の語句・歌人・読み・番号で検索可）
- 各首に「引用文をコピー」ボタン（見出し＋本文＋読み＋歌人＋出典のプレーンテキスト）
- JSON API：`/api/random`、`/api/poem/<番号>`、`/api/search?q=...`

## データについて
- 収録は小倉百人一首（藤原定家撰）の全100首。歌番号・上の句・下の句・歌人・読み（歴史的仮名遣い）付き。
- 歌は古典作品でパブリックドメイン。本文は定番の小倉百人一首の本文に基づき、Hyakunin Isshu – Complete Poem List（hyakuninisshu.com）の一覧と照合して収録した。
- 表記には版による異同がありうる（例：漢字／かな表記の違い）。

## 動かし方
```bash
pip install -r requirements.txt
python app.py
```

## テスト
```bash
pip install pytest
pytest tests/
```
