"""核对各平台 CI 制品，为 GitHub Release 准备稳定下载名和统一校验清单。"""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

if __package__:
    from . import build_agent_packages as agents
else:
    import build_agent_packages as agents


ROOT = Path(__file__).resolve().parents[1]
SHARED_FILES = ("SKILL.md", "references/automation.md", "references/interactions.md", "references/processing.md")


def prepare(artifacts, output):
    lock = json.loads((ROOT / "skills/goodwen/scripts/runtime-lock.json").read_text(encoding="utf-8"))
    version = lock["version"]
    groups = {
        f"goodwen-{platform}": {
            platform: (f"goodwen-local-{version}-{platform}.zip", "goodwen/scripts/runtime-lock.json")
        }
        for platform in lock["platforms"]
    }
    groups["goodwen-agents"] = {
        "chatgpt": (f"goodwen-chatgpt-{version}.zip", "plugin.json"),
        "workbuddy": (f"goodwen-connector-{version}.zip", "connector-meta.json"),
        "doubao": (f"goodwen-doubao-{version}.zip", "plugin.json"),
    }
    if {p.name for p in artifacts.iterdir()} != set(groups):
        raise ValueError("构建批次未包含完整的平台组")
    agents.validate_packages(expected_scopes=None)
    online = agents.shared_files()
    shared = {name: online["skills/goodwen/" + name] for name in SHARED_FILES}
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    manifest = {
        "tag": f"v{version}", "commit": commit,
        "shared": {name: hashlib.sha256(data).hexdigest() for name, data in shared.items()},
        "packages": {},
    }
    verified = []
    for group, packages in groups.items():
        folder = artifacts / group
        expected = {filename for filename, _ in packages.values()}
        if {p.name for p in folder.iterdir()} != expected | {"SHA256SUMS"}:
            raise ValueError(f"{group} 制品清单不符")
        checks = (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        for platform, (filename, metadata) in packages.items():
            source = folder / filename
            public_name = f"goodwen-{platform}.zip"
            with source.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if len(checks) != len(packages) or f"{digest}  {filename}" not in checks:
                raise ValueError(f"{filename} 的 SHA-256 与构建回执不一致")
            with ZipFile(source) as package:
                if platform == "doubao":
                    agents.validate_doubao_size(source, package)
                if package.testzip():
                    raise ValueError(f"{filename} 未通过 ZIP 校验")
                if json.loads(package.read(metadata))["version"] != version:
                    raise ValueError(f"{filename} 内嵌版本不符")
                if group == "goodwen-agents":
                    files = agents.package_files(platform, online)
                    if sorted(package.namelist()) != sorted(files) or any(
                        package.read(name) != data for name, data in files.items()
                    ):
                        raise ValueError(f"{filename} 平台文件或共用技能与发行源码不符")
                elif any(package.read("goodwen/" + name) != data for name, data in shared.items()):
                    raise ValueError(f"{filename} 未通过共用技能校验")
            manifest["packages"][platform] = {"version": version, "file": public_name, "sha256": digest}
            verified.append((source, public_name, digest))
    output.mkdir(parents=True, exist_ok=False)
    for source, name, _ in verified:
        shutil.copyfile(source, output / name)
    sums = [f"{digest}  {name}" for _, name, digest in verified]
    (output / "SHA256SUMS").write_text("\n".join(sorted(sums)) + "\n", encoding="utf-8")
    (output / "release-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    notes = f"""用 Goodwen 制作问卷，在本机试填、现场收卷，或发布到 goodwen.cc 给外部填写者。

| 用途 | 版本 | 选择的文件 |
| --- | --- | --- |
| Windows x64、macOS Apple Silicon、Linux x64（glibc） | {version} | 对应系统的 `goodwen-<系统>-<架构>.zip` |
| ChatGPT 插件提交包 | {version} | `goodwen-chatgpt.zip` |
| WorkBuddy 连接器提交包 | {version} | `goodwen-workbuddy.zip` |
| 豆包标准协议插件提交包 | {version} | `goodwen-doubao.zip` |

本地包已附运行环境。平台提交包供发布人在对应平台提审。在 Assets 下载对应 ZIP，用同页的 `SHA256SUMS` 核对文件。
[图文操作教程](https://github.com/goodwen-cloud/goodwen/blob/v{version}/docs/guide.md) · [注册并打开 Goodwen](https://goodwen.cc/login)
"""
    (output / "notes.md").write_text(notes, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.artifacts, args.output)
