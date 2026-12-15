"""Generate local artifacts or synchronize an explicitly selected checkout."""

import argparse
import difflib
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDER = [
    "github-flow",
    "issue-management",
    "branching",
    "conventional-commits",
    "commit-granularity",
    "pull-requests",
    "testing",
    "code-review",
    "merge-strategy",
    "ai-agents",
]
START = "<!-- devstd:start -->"
END = "<!-- devstd:end -->"
PIN = "9376e72605ff892c4ed0a896f897b03c81121d19"
CALLER = ".github/workflows/development-standards.yml"


def render():
    body = (
        "\n\n".join(
            (ROOT / "standards" / f"{key}.md").read_text().strip() for key in ORDER
        )
        + "\n"
    )
    docs = {
        "AGENTS.md": "# 開発標準 — PROFILE\n\n" + body,
        "CLAUDE.md": "@AGENTS.md\n",
        "CONTRIBUTING.md": "# 開発の進め方 — PROFILE\n\n" + body,
    }
    return docs, body


def outputs():
    docs, body = render()
    result = {"templates/" + k: START + "\n" + v + END + "\n" for k, v in docs.items()}
    result["AGENTS.md"] = (
        "# 開発標準の保守\n\n[CONTRIBUTING.md](CONTRIBUTING.md) の手順を守る。原本は standards/ にあり、生成物だけを直接変更しない。個別プロジェクトの情報を配布物に含めない。\n\n"
        + body
    )
    result["CLAUDE.md"] = (
        "@AGENTS.md\n\n変更後は `python3 scripts/devstd.py check` を実行する。\n"
    )
    result["CONTRIBUTING.md"] = (
        "# このリポジトリへの貢献（Personal）\n\n1. Issue を確認し、最新の main から作業ブランチを作る。\n2. 本文は standards/、生成方法は scripts/devstd.py、共通検査は .github/workflows/policy.yml を編集する。変更履歴の未リリース欄に影響を書く。\n3. Python 3.11 以上で `python3 scripts/devstd.py build`、`python3 scripts/devstd.py check`、`python3 -m unittest discover -s tests`、`actionlint` を実行し、生成差分をレビューする。\n4. PRには影響する配布先と移行方法を記載する。マージとリリースは別の承認が必要。公開済みタグを移動しない。\n\n"
        + body
    )
    result["skills/development-workflow/SKILL.md"] = (
        "---\nname: development-workflow\ndescription: Use when developing via GitHub Flow. Check commits and PRs.\n---\n\n"
        + body
    )
    for p in (ROOT / "templates/.github").rglob("*.md"):
        result[str(p.relative_to(ROOT / "templates"))] = p.read_text()
    return result


def merge(old, new):
    if START not in old and END not in old:
        if "## 開発標準 v1.0.0" in old:
            prefix, sep, suffix = old.partition("## 開発標準 v1.0.0 — ")
            profile, _, body = suffix.partition("\n")
            known = [
                "14224f1d49fae6c7199ecaee586ca1e5e5f6a923958a4b2ba2038b10c5932ef4",
                "15737c1b5c0089943527c80cf79ed6eb60f7c694715db9643390577c17ad5dee",
                "fa506cd6b6d241dd3f3252f1b144d67f5805fda53e718266b94d091dde434f4b",
            ]
            if (
                not sep
                or profile not in ("Team", "Personal")
                or hashlib.sha256(body.encode()).hexdigest() not in known
            ):
                raise ValueError("modified legacy block; review manually")
            return prefix + new
        return old + ("\n\n" if old else "") + new
    if (
        old.count(START) != 1
        or old.count(END) != 1
        or old.index(END) < old.index(START)
    ):
        raise ValueError("invalid devstd markers")
    return old.split(START)[0] + new.rstrip("\n") + old.split(END)[1]


def apply(root, files, write, external=False):
    changes = {}
    for name, text in files.items():
        path = root / name
        if path.resolve() != path or (path.exists() and not path.is_file()):
            raise ValueError(name)
        old = path.read_bytes().decode() if path.exists() else ""
        if external and name != CALLER:
            text = merge(old, text)
        if (
            external
            and name == CALLER
            and old
            and re.sub(r"@[a-f0-9]{40}", "@SHA", old)
            != re.sub(r"@[a-f0-9]{40}", "@SHA", text)
        ):
            raise ValueError("custom workflow: review manually")
        if old != text:
            changes[path] = text
            print(
                "".join(
                    difflib.unified_diff(
                        old.splitlines(True), text.splitlines(True), name, name
                    )
                )
            )
    if write:
        for p, text in changes.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
    return bool(changes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["build", "check", "sync"])
    parser.add_argument("--target", type=Path)
    parser.add_argument("--profile", choices=["Team", "Personal"])
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--pr", type=int, metavar="ISSUE")
    args = parser.parse_args()
    if args.mode != "sync":
        changed = apply(ROOT, outputs(), args.mode == "build")
        return int(changed and args.mode == "check")
    if not args.target or not args.profile:
        parser.error("specify --target and --profile")
    root = args.target.resolve()

    def run(*argv):
        return subprocess.check_output(argv, cwd=root, text=True).strip()

    if root == ROOT or Path(run("git", "rev-parse", "--show-toplevel")) != root:
        parser.error("use another checkout root")
    files = {
        k: outputs()["templates/" + k].replace("PROFILE", args.profile)
        for k in render()[0]
    }
    files[CALLER] = (ROOT / "templates" / CALLER).read_text()
    if args.pr is None:
        return int(apply(root, files, args.write, True) and not args.write)
    if args.write or args.pr < 1 or run("git", "status", "--porcelain"):
        parser.error("use clean checkout and positive Issue number")
    branch = run("git", "branch", "--show-current")
    base = run(
        "gh",
        "repo",
        "view",
        "--json",
        "defaultBranchRef",
        "--jq",
        ".defaultBranchRef.name",
    )
    if not re.fullmatch("chore/[a-z0-9-]+", branch) or branch == base:
        parser.error("use chore/ branch")
    if (
        run("gh", "issue", "view", str(args.pr), "--json", "state", "--jq", ".state")
        != "OPEN"
    ):
        parser.error("issue not open")
    if (
        run("git", "rev-parse", "HEAD")
        != run("git", "ls-remote", "origin", "refs/heads/" + base).split()[0]
    ):
        parser.error("start from the current remote default branch")
    if run("git", "ls-remote", "origin", "refs/heads/" + branch):
        parser.error("use a new branch")
    if not apply(root, files, True, True):
        return 0
    title = "chore(standards): 共通開発規約を更新する"
    run("git", "add", "--", *files)
    run("git", "diff", "--cached", "--check")
    run("git", "commit", "-m", title)
    run("git", "push", "origin", "HEAD:refs/heads/" + branch)
    print(
        run(
            "gh",
            "pr",
            "create",
            "--draft",
            "--base",
            base,
            "--head",
            branch,
            "--title",
            title,
            "--body",
            f"共通規約と固定版CIを同期。git diff --check 実施済み。個別規約との整合とCIを確認してください。\n\nCloses #{args.pr}",
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
