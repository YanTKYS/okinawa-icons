# 実装者向けの案内

このリポジトリで作業する人とAIエージェントが、最初に読む文書です。

- **デザイン・命名・メタデータ・確認方法**：[docs/design-guidelines.md](docs/design-guidelines.md)
- **利用条件と適用範囲**：[LICENSE.md](LICENSE.md)
- **ライセンスの経緯と地理データ**：[docs/licensing.md](docs/licensing.md)
- **収録と保留の一覧**：[icons/metadata.json](icons/metadata.json)

## 基本ルール

- `icons/` を変えたら `python3 tools/validate.py` を実行し、見え方も目視で確認する。
- `icons/` を変えたら `python3 tools/build_gallery.py` も実行し、`gallery/data.js` を一緒にコミットする。
- `prototypes/` は制作の記録。Issueやユーザーの指示なしに変更・削除しない。
- 収録アイコンはCC0 1.0、コードと文書はMIT。条件・適用範囲・著作権表示の変更や「公開済み」といった表示は、ユーザーの承認を得てから行う。
- 収録するアイコンは、CC0で提供できるオリジナルに限る。第三者の素材やデータを使うものは、承認を得て個別に扱う。
- 保留中（`held`）の題材を `icons/` に置かない。
- 確かめられないことを断定しない。文化や地理の未確認事項は `metadata.json` の `unverified` に残す。
- サイトの公開とリリースは、ユーザーがActionsから手動で行う（[手順](docs/release.md)）。作業中にPagesの公開、タグやReleaseの作成をしない。
- リリースの版は `VERSION` で決まる。リリース対象のPRで、ユーザーが決めた版に書き換える。版を自分で決めない。版の更新だけのIssueやPRは、原則として作らない。
- PRには確認したことと未実施のことを分けて書く。マージはユーザーが行う。
