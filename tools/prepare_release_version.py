"""按上一公开发行和本次打包内容准备下一个版本。"""

import argparse
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
LOCK = Path("skills/goodwen/scripts/runtime-lock.json")
RUNTIME = Path("skills/goodwen/scripts/goodwen_local/__init__.py")
PLATFORM_METADATA = (
    Path("packages/chatgpt/plugin.json"),
    Path("packages/doubao/plugin.json"),
    Path("packages/workbuddy/connector-meta.json"),
)
RELEASE_INPUTS = (
    "skills/goodwen",
    "packages/chatgpt",
    "packages/doubao",
    "packages/workbuddy",
    "tools/build_agent_packages.py",
    "tools/build_release.py",
    "tools/prepare_release.py",
    "docs/build-plan.md",
    "docs/guide.md",
    "docs/media",
    "LICENSE",
    "NOTICE",
)


def parse_version(value):
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value):
        raise ValueError(f"发行版本必须为 X.Y.Z，收到 {value!r}")
    return tuple(map(int, value.split(".")))


def prepare_version(published_tag, root=ROOT):
    if not published_tag.startswith("v"):
        raise ValueError(f"发行标签必须以 v 开头，收到 {published_tag!r}")
    published = parse_version(published_tag[1:])
    diff = subprocess.run(
        ["git", "diff", "--quiet", f"refs/tags/{published_tag}", "HEAD", "--", *RELEASE_INPUTS],
        cwd=root,
    )
    if diff.returncode == 0:
        return ""
    if diff.returncode != 1:
        diff.check_returncode()

    lock = json.loads((root / LOCK).read_text(encoding="utf-8"))
    current = parse_version(lock["version"])
    major, minor, patch = published
    version = lock["version"] if current > published else f"{major}.{minor}.{patch + 1}"

    # 先准备全部版本文件，已有版本号可在构建失败后重用。
    updates = {}
    for relative in (LOCK, *PLATFORM_METADATA):
        path = root / relative
        config = lock if relative == LOCK else json.loads(path.read_text(encoding="utf-8"))
        if config["version"] != version:
            config["version"] = version
            updates[path] = json.dumps(config, ensure_ascii=False, indent=2) + "\n"

    runtime = root / RUNTIME
    source = runtime.read_text(encoding="utf-8")
    updated, count = re.subn(r'^__version__ = "[0-9.]+"$', f'__version__ = "{version}"', source, flags=re.M)
    if count != 1:
        raise ValueError(f"找不到 {RUNTIME} 的发行版本")
    if updated != source:
        updates[runtime] = updated
    for path, content in updates.items():
        path.write_text(content, encoding="utf-8")
    return version


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("published_tag")
    args = parser.parse_args()
    print(prepare_version(args.published_tag))
