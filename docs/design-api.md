# 設計書：税込金額 API

| 項目 | 内容 |
|---|---|
| 文書番号 | DES-002 |
| 版 | 1.0 |
| 作成日 | 2026-12-16 |
| 対象 | `app/server.py`、`app/tax.py`、`tests/` |
| 関連 | 計算のきまりは DES-001（税込金額の計算）に従う。`app/tax.py` と `tests/test_tax.py` は DES-001 のものをそのまま使う |

## 1. 目的

DES-001 の税込計算を、Kubernetes 上で動く Web API として提供する。

## 2. 機能要件

| ID | 要件 |
|---|---|
| FR-A1 | `GET /tax?amount=<税抜金額>&category=<standard または reduced>` で、税込金額を JSON で返す |
| FR-A2 | 正しく計算できたら HTTP 200 と `{"amount", "category", "price_with_tax"}` を返す |
| FR-A3 | 入力が正しくなければ HTTP 400 と `{"error": 理由}` を返す |
| FR-A4 | `GET /healthz` は HTTP 200 と `{"status": "ok"}` を返す（Kubernetes の起動確認に使う。ひな形のまま） |
| FR-A5 | 上記以外のパスは HTTP 404 |

## 3. 入力チェック

| ID | 条件 | 応答 |
|---|---|---|
| VR-A1 | `amount` または `category` がない | 400 |
| VR-A2 | `amount` が半角数字だけでできていない（負の数・小数・文字を含む） | 400 |
| VR-A3 | `category` が `standard`・`reduced` 以外 | 400 |

## 4. テストの方針

DES-001 5章と同じ技法（同値分割・境界値・要件の網羅）で選ぶ。HTTP の層は、関数（`handle`）での確認に加えて、実際にサーバーを立てて HTTP で問い合わせる確認も行う。

完了の基準：

- すべてのテストが CI で成功し、カバレッジ判定が品質ルール（`quality-rules.toml`：C1 100%）で OK
- コードのスキャン（Bandit）・ライブラリのスキャン（pip-audit）・イメージのスキャン（Trivy）で問題がない
- PR で CI が通ってから merge し、タグ `v1.0.0` を付けてイメージを公開する
- マニフェストのリポジトリで版を上げ、Argo CD でデプロイされたアプリが FR-A1 どおりに答える（CD の動作確認）

## 5. テストケース

| ID | 対応 | 観点 | 入力 | 期待値 |
|---|---|---|---|---|
| TC-A1 | FR-A1, FR-A2 | 同値分割（標準） | `/tax?amount=1000&category=standard` | 200、price_with_tax = 1100 |
| TC-A2 | FR-A1, FR-A2 | 同値分割（軽減） | `/tax?amount=1000&category=reduced` | 200、price_with_tax = 1080 |
| TC-A3 | FR-A2 | 境界値（0） | `/tax?amount=0&category=standard` | 200、price_with_tax = 0 |
| TC-A4 | VR-A1 | 同値分割（なし） | `/tax?category=standard` ／ `/tax?amount=100` | 400 |
| TC-A5 | VR-A2 | 境界値・同値分割 | amount が `-1` ／ `1.5` ／ `abc` ／ 空 | 400 |
| TC-A6 | VR-A3 | 同値分割 | category が `luxury` | 400 |
| TC-A7 | FR-A3 | HTTP 経由 | 実際のサーバーに TC-A1・TC-A6 を問い合わせる | 200 ／ 400 |
| TC-A8 | FR-A4, FR-A5 | ひな形のまま | `/healthz` ／ `/nothing` | 200 ／ 404 |
