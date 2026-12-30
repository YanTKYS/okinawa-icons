# サイトの公開とリリース

ギャラリーの公開と、SVG素材集（ZIP）のリリースは、GitHubの画面から別々に手動で実行します。どちらも `main` の内容だけを対象とし、検査に失敗すると途中で止まります。リリースの版は、最上位の [VERSION](../VERSION) で決まります。

| 作業 | Workflow | できるもの |
|---|---|---|
| ギャラリーを公開・更新する | [サイトを公開](https://github.com/YanTKYS/okinawa-icons/actions/workflows/pages.yml) | <https://yantkys.github.io/okinawa-icons/> |
| 素材集を配布する | [リリースを作成](https://github.com/YanTKYS/okinawa-icons/actions/workflows/release.yml) | 注釈付きタグと、`okinawa-icons-（版）-svg.zip` を添付した[Release](https://github.com/YanTKYS/okinawa-icons/releases) |

## 手順

### 1. Pagesの設定を確かめる（初回だけ）

リポジトリの **Settings → Pages → Build and deployment → Source** を **GitHub Actions** にします。

「Deploy from a branch」のままだと、試作品や保留中の素材、開発用の文書を含む**リポジトリ全体**が公開され、`main` が変わるたびに更新されます。この設定のままでは、Workflowは公開せずに止まります。

設定を切り替えても、前の内容が残ることがあります。続けて手順2を実行し、置き換えてください。すぐに公開を止めたいときは、同じ画面の「Unpublish site」を使います。その後も、手順2でまた公開できます。

### 2. サイトを公開する

1. **Actions → サイトを公開 → Run workflow** を開き、Branchが `main` であることを確かめて実行する。
2. 緑のチェックが付いたら、<https://yantkys.github.io/okinawa-icons/> を開く。反映に数分かかることがある。
3. 次を確かめる。
   - アイコンの一覧が出て、検索、SVGとPNGの取得、「利用条件と例外」が動く。
   - `https://yantkys.github.io/okinawa-icons/prototypes/codex/index.html` が「404」になる（開発用のファイルが公開されていない）。

### 3. リリースを作る

1. `main` の [VERSION](../VERSION) が、これから出す版になっていることを確かめる。公開済みの版のままなら、タグもリリースも作らずに止まる。
2. **Actions → リリースを作成 → Run workflow** を開き、Branchが `main` であることを確かめて実行する。版の入力はない。
3. [Releases](https://github.com/YanTKYS/okinawa-icons/releases) で、版の名前、対象のコミット、添付されたZIPを確かめる。ZIPを展開し、`README.md` とSVGが入っていることを見る。

サイトとリリースで同じ内容を使うときは、間に `main` を変えずに続けて実行します。それぞれの実行画面に出るコミットが同じなら、同じ内容です。

「Source code」のZIPはGitHubが自動で付けるもので、試作品なども含みます。素材集としては案内しません。

## 更新するとき

1. 権利・出典・未確認事項を確かめ、変更をPRで `main` に入れる。`icons/` を変えたときは `python3 tools/build_gallery.py` の結果も含める。忘れると、公開もリリースも途中で止まる。
2. リリースするときは、次の版をユーザーが決め、同じPRで `VERSION` を書き換える（`v1.2.3` の形で1行だけ。例：`v0.4.0` の次は、題材の追加なら `v0.5.0`、修正だけなら `v0.4.1`）。版の更新だけのIssueやPRは、原則として作らない。リリースしない変更では書き換えない。
3. マージしたら、手順2と3を実行する。

## 失敗したとき

赤い×の付いた工程を開くと、理由が日本語で出ます。

| 状態 | 対応 |
|---|---|
| VERSIONの読み取り、検査、ZIPの作成で止まった | 何も公開・作成されていない。原因を直して `main` に入れ、最初から実行する |
| 「タグとリリースの作成」で止まった | [Releases](https://github.com/YanTKYS/okinawa-icons/releases) と [Tags](https://github.com/YanTKYS/okinawa-icons/tags) を見て、どこまでできたかを確かめる |
| ├ タグもリリースもない、またはタグだけある | 同じ実行画面の **Re-run failed jobs** で続きから進める。同じコミットのタグは、そのまま使われる |
| ├ リリースの下書き（Draft）が残っている | 下書きを削除してから **Re-run failed jobs** を実行する |
| └ 公開済みのリリースがある | 上書きはしない。内容に問題があれば、直して次の版を出す。新しい内容を出すつもりだったときは、`VERSION` の更新を忘れているので、次の版にして `main` に入れる |
| タグが別のコミットを指していると出た | タグは動かさず、`VERSION` を次の版にして `main` に入れる |

作成したZIPは、実行画面に7日間残ります。それを過ぎたときは、最初から実行します。

## 公開するもの、しないもの

正本は [metadata.json](../icons/metadata.json) の `included` と各題材の `styles` です。件数は自動で決まります。

| | 入るもの |
|---|---|
| サイト | `index.html`、`license.html`、`favicon.svg`、`style.css`、`app.js`、`data.js` の6ファイルだけ。`favicon.svg` はサイト用の図で、収録アイコンには数えない。ギャラリーで使うファイルを増やしたときは [stage_release.py](../tools/stage_release.py) の許可リストに加える |
| ZIP | 収録SVG（原本と同じ内容・同じフォルダ）、使い方の `README.md`、`LICENSE.md`、`LICENSES/`、収録題材だけの `icons/metadata.json` |

保留中の題材、`prototypes/`、開発用のコードと文書は、どちらにも入りません。ただし、公開リポジトリなので、GitHub上では閲覧できます。

利用条件は [LICENSE.md](../LICENSE.md) のとおりです。全文の正本は `LICENSES/` で、`gallery/license.html` と食い違うと検査で止まります。条件や範囲を変えるときは、所有者の承認を得ます。

出典の表示が必要な素材を加えるときは、[出典表示の仕様](design-guidelines.md#出典表示が必要な素材)に従います。`metadata.json` の `attribution` に書いた出典とライセンスは、ZIPの `README.md` とリリースの本文にも載ります。糸満市の輪郭は保留を続けます。検討するときは[問い合わせ先と質問案](licensing.md#問い合わせ先と質問案)を使います。

## 手元で確かめる

Python 3の標準ライブラリとGitだけを使います。リポジトリの最上位で実行します。公開やタグの作成はしません。

```bash
python3 tools/stage_release.py ../okinawa-release
```

```bash
python3 tools/package_release.py "$(cat VERSION)" ../okinawa-release
```

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory ../okinawa-release/site
```

`http://127.0.0.1:8000/` を開くか、`site/index.html` を直接開いて確かめます。出力先には、まだない名前を指定します。既存のファイルは上書きしません。生成したものはコミットしません。

Workflowで使うActionsは、GitHub公式のものだけを、コミットSHAで固定しています。更新するときは、公式リポジトリでタグとSHAを確かめ、横のコメントも直します。
