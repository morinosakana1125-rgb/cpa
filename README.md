# 会計士を目指す魚

公認会計士の勉強方法・試験情報・就活情報をまとめるサイトです。

公開URL: https://morinosakana1125-rgb.github.io/cpa/

## 構成

- `content/articles/*.html` … 記事の本文（先頭にタイトルなどのメタ情報）
- `tools/build.py` … 本文からページ一式を生成するスクリプト
- `assets/style.css` … デザイン
- それ以外の `.html` / `sitemap.xml` … 生成されたページ（直接編集しない）

## 記事の追加・更新

1. `content/articles/<英数字のファイル名>.html` を作る（既存記事の先頭コメントをまねる）
   - `category`: `study`（勉強方法）/ `exam`（試験情報）/ `career`（就活・キャリア）
   - `stage`: `before`（目指すと決めたら）/ `until`（合格まで）/ `after`（合格したら）
   - 更新したときは `updated: YYYY-MM-DD` を追加
   - 導入の直後（目次の前）に、必ず「この記事でわかること」の枠（`<div class="box">`）を入れる。結論を3点ほど、本文と一致する内容で書く（AIO対策）
2. `python3 tools/build.py` を実行
3. 変更をコミットして push

勉強方法の記事枠（総論／短答式／論文式／補習所考査）は `tools/build.py` の `STUDY_PLAN` で管理しています。
`STUDY_PLAN` にあるファイル名で記事を作ると、「準備中」が自動で記事に置き換わります。
