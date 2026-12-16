"""品質ルール（quality-rules.toml）に沿って、カバレッジを OK／NG と判定する。

使い方（テストを実行して .coverage ができたあと）:
    python tools/check_coverage.py

- 判定結果を画面に出し、GitHub Actions の中なら実行画面（Summary）にも表で出す
- NG のときは終了コード 1 を返し、CI を失敗にする
"""

import json
import os
import pathlib
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / "quality-rules.toml"
NAMES = {"C0": "C0（命令網羅）", "C1": "C1（分岐網羅）"}


def load_rules():
    rules = tomllib.loads(RULES.read_text(encoding="utf-8"))["coverage"]
    if rules["criterion"] not in NAMES:
        sys.exit(f"品質ルールの criterion が不正です: {rules['criterion']!r}（C0 か C1）")
    return rules


def load_coverage():
    out = ROOT / "coverage.json"
    subprocess.run([sys.executable, "-m", "coverage", "json", "-q", "-o", str(out)], cwd=ROOT, check=True)
    data = json.loads(out.read_text(encoding="utf-8"))
    out.unlink()
    return data


def rate(summary, criterion, no_branch_as_full):
    if criterion == "C0":
        covered, total = summary["covered_lines"], summary["num_statements"]
    else:
        covered, total = summary["covered_branches"], summary["num_branches"]
    if total == 0:
        return (100.0 if no_branch_as_full else 0.0), covered, total
    return covered * 100 / total, covered, total


def main():
    rules = load_rules()
    crit, threshold = rules["criterion"], float(rules["threshold"])
    full = rules.get("no_branch_as_full", True)
    target = rules.get("target", "").replace("\\", "/")
    data = load_coverage()

    rows, covered_sum, total_sum = [], 0, 0
    for name, f in sorted(data["files"].items()):
        if target and not name.replace("\\", "/").startswith(target):
            continue
        pct, c, t = rate(f["summary"], crit, full)
        covered_sum, total_sum = covered_sum + c, total_sum + t
        if crit == "C1":
            missing = ", ".join(f"{a}→{b}" for a, b in f.get("missing_branches", []))
        else:
            missing = ", ".join(map(str, f.get("missing_lines", [])))
        rows.append((name, c, t, pct, missing))

    if total_sum == 0:
        total_pct = 100.0 if full else 0.0
    else:
        total_pct = covered_sum * 100 / total_sum
    ok = total_pct >= threshold
    verdict = "OK" if ok else "NG"
    label = NAMES[crit]

    # 画面への出力
    print(f"品質ルール: {label} が {threshold:g}% 以上（対象: {target or '全体'}）")
    for name, c, t, pct, missing in rows:
        note = f"  未通過: {missing}" if missing else ""
        print(f"  {name:<20} {c:>3}/{t:<3} {pct:6.1f}%{note}")
    print(f"判定: {verdict}（{label} {total_pct:.1f}% / 基準 {threshold:g}%）")

    # GitHub Actions の Summary への出力
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        unit = "分岐" if crit == "C1" else "命令"
        lines = [
            f"## カバレッジ判定：{'✅ OK' if ok else '❌ NG'}",
            "",
            f"- 品質ルール：**{label} が {threshold:g}% 以上**（`quality-rules.toml`）",
            f"- 結果：**{total_pct:.1f}%**（{covered_sum} / {total_sum} {unit}）",
            "",
            f"| ファイル | 通過した{unit} | 全{unit} | {label} | 通っていない{unit} |",
            "|---|---:|---:|---:|---|",
        ]
        lines += [f"| `{n}` | {c} | {t} | {p:.1f}% | {m or '—'} |" for n, c, t, p, m in rows]
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
