# 実装者向けの案内

このリポジトリで作業する人とAIエージェントが、最初に読む文書です。

- **デザイン・命名・メタデータ・確認方法**：[docs/design-guidelines.md](docs/design-guidelines.md)
- **ライセンスと地理データ**：[docs/licensing.md](docs/licensing.md)
- **収録と保留の一覧**：[icons/metadata.json](icons/metadata.json)

## 基本ルール

- `icons/` を変えたら `python3 tools/validate.py` を実行し、見え方も目視で確認する。
- `icons/` を変えたら `python3 tools/build_gallery.py` も実行し、`gallery/data.js` を一緒にコミットする。
- `prototypes/` は制作の記録。Issueやユーザーの指示なしに変更・削除しない。
- ライセンスを独断で決めない。`LICENSE` の追加や「公開済み」「自由に利用可」といった表示は、ユーザーの承認を得てから行う。
- 保留中（`held`）の題材を `icons/` に置かない。
- 確かめられないことを断定しない。文化や地理の未確認事項は `metadata.json` の `unverified` に残す。
- PRには確認したことと未実施のことを分けて書く。マージはユーザーが行う。
