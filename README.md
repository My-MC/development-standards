# Development Standards

人とAIが同じ手順で開発するための規約です。正式な本文は `standards/`、このリポジトリの変更方法は [CONTRIBUTING.md](CONTRIBUTING.md)、変更履歴は [CHANGELOG.md](CHANGELOG.md) を参照してください。

1. [GitHub Flow](standards/github-flow.md)
2. [Issue](standards/issue-management.md)
3. [ブランチ](standards/branching.md)
4. [Conventional Commits](standards/conventional-commits.md)
5. [コミットの粒度](standards/commit-granularity.md)
6. [Pull Request](standards/pull-requests.md)
7. [検証](standards/testing.md)
8. [レビュー](standards/code-review.md)
9. [マージ](standards/merge-strategy.md)
10. [AIへの指示](standards/ai-agents.md)

## 配布と更新

Python 3.11 以上を使い、ここで `python3 scripts/devstd.py build` を実行するとルートのガイド、配布用文書と [共通スキル](skills/development-workflow/SKILL.md) を再生成します。`check` は生成差分があれば終了コード 1 です。スキルは対応するクライアントのスキルディレクトリへフォルダ単位で配置します。

```sh
# 対象の clone を指定。差分ありは 1、変更なしは 0
python3 scripts/devstd.py sync --target ../project --profile Team
# 次のいずれかを選択：ローカル編集のみ、または Issue 42 の Draft PR 作成
python3 scripts/devstd.py sync --target ../project --profile Team --write
# python3 scripts/devstd.py sync --target ../project --profile Team --pr 42
```

個人は Personal を指定。`--pr` は gh と origin が同じリポジトリを指す専用 clone で、最新の既定ブランチから新しい `chore/` ブランチを切って使います。先に既存PRを確認し、未マージの導入PRには重ねないでください。途中で失敗した場合、再実行前にローカル差分とリモートブランチを確認します。

同期対象は AGENTS.md、CLAUDE.md、CONTRIBUTING.md の devstd マーカー内と固定SHAの呼び出し側です。独自記述はマーカー外に置きます。旧版の既知の末尾だけを移行し、編集済み旧版や独自ワークフローは手動確認で止めます。Issue・PRテンプレートは [templates/.github](templates/.github) から必要に応じて採用し、既存のものは自動上書きしません。共通CIの更新時は呼び出しテンプレートのSHAと版コメントをレビューします。

## 共通CI

AGENTS.md に本規約への参照と版を記録し、`.github/workflows/policy.yml` を `pull_request`（opened, edited, synchronize, reopened）から完全なコミットSHAで呼び出す。権限は contents と pull-requests の read のみ。題・ブランチ・Issue参照・非マージコミットの形式を検査する。日本語の質、粒度、Issueの実在、マージ方式はレビューで確認する。Dependabot と Renovate のPRは手動確認。250コミットを超えるPRは分割する。更新も差分を確認してPRで行う。
