# gitops-demo-tax-app

gitops-demo-tax のアプリコード。ゴールデンパス（scaffold.py）から払い出した。

- main への変更は PR で行い、CI（テストとカバレッジ判定・コードのスキャン（Bandit）・ライブラリのスキャン（pip-audit）・イメージのスキャン（Trivy））が通ってから merge する
- 区切りでタグ（v1.0.0 など）を付ける
