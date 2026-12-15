## Conventional Commits

コミットとPRの題は `type(scope): 日本語の説明`。例: `fix(auth): 期限切れのセッションを拒否する`。範囲は必要に応じて指定する。

|種類|用途|
|---|---|
|feat / fix|機能追加 / 不具合修正|
|docs / style|文書 / 整形|
|refactor / perf|内部整理 / 高速化|
|test / build / ci|テスト / ビルド・依存関係 / CI|
|chore / revert|保守 / 取り消し|

破壊的変更は `feat(api)!: 応答形式を変更する` とし、本文に `BREAKING CHANGE:` と移行方法を書く。
