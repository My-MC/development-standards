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

## 共通CI

AGENTS.md に本規約への参照と版を記録し、`.github/workflows/policy.yml` を `pull_request`（opened, edited, synchronize, reopened）から完全なコミットSHAで呼び出す。権限は contents と pull-requests の read のみ。題・ブランチ・Issue参照・非マージコミットの形式を検査する。日本語の質、粒度、Issueの実在、マージ方式はレビューで確認する。Dependabot と Renovate のPRは手動確認。250コミットを超えるPRは分割する。更新も差分を確認してPRで行う。
