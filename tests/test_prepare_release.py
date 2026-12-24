import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from skills.goodwen.scripts.goodwen_local import __version__
from tools.build_agent_packages import build_packages
from tools.prepare_release import ROOT, SHARED_FILES, prepare


class ReleaseManifestTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.artifacts = Path(directory.name) / "artifacts"
        self.output = Path(directory.name) / "release"
        lock = json.loads((ROOT / "skills/goodwen/scripts/runtime-lock.json").read_bytes())
        self.assertEqual(lock["version"], __version__)
        self.archives = {}
        for platform in lock["platforms"]:
            folder = self.artifacts / f"goodwen-{platform}"
            folder.mkdir(parents=True)
            archive = folder / f"goodwen-local-{__version__}-{platform}.zip"
            with ZipFile(archive, "w") as package:
                package.writestr("goodwen/scripts/runtime-lock.json", json.dumps(lock))
                for name in SHARED_FILES:
                    package.write(ROOT / "skills/goodwen" / name, "goodwen/" + name)
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            (folder / "SHA256SUMS").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
            self.archives[platform] = archive
        for archive, meta in build_packages(self.artifacts / "goodwen-agents"):
            self.archives[meta["platform"]] = archive

    def test_public_manifest_and_checksums_match_all_six_archives(self):
        prepare(self.artifacts, self.output)
        manifest = json.loads((self.output / "release-manifest.json").read_bytes())
        platforms = {"windows-x64", "macos-arm64", "linux-x64", "chatgpt", "workbuddy", "doubao"}
        self.assertEqual(set(manifest["packages"]), platforms)
        self.assertEqual(
            {p.name for p in self.output.iterdir()},
            {"SHA256SUMS", "release-manifest.json", "notes.md", *(f"goodwen-{p}.zip" for p in platforms)},
        )
        self.assertEqual(len(manifest["commit"]), 40)
        sums = []
        for platform, item in manifest["packages"].items():
            self.assertEqual(item["version"], __version__)
            self.assertEqual(item["file"], f"goodwen-{platform}.zip")
            digest = hashlib.sha256(self.archives[platform].read_bytes()).hexdigest()
            self.assertEqual(item["sha256"], digest)
            self.assertEqual(hashlib.sha256((self.output / item["file"]).read_bytes()).hexdigest(), digest)
            sums.append(f"{digest}  {item['file']}")
        self.assertCountEqual((self.output / "SHA256SUMS").read_text().splitlines(), sums)
        for name in SHARED_FILES:
            self.assertEqual(manifest["shared"][name], hashlib.sha256((ROOT / "skills/goodwen" / name).read_bytes()).hexdigest())

    def test_missing_submission_blocks_release(self):
        self.archives["workbuddy"].unlink()
        with self.assertRaisesRegex(ValueError, "制品清单"):
            prepare(self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def check_changed_file_rejected(self, platform, path, data, error):
        # 即使构建回执的摘要相符，也要拒绝来自其他版本的文件。
        archive = self.archives[platform]
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        with ZipFile(archive) as package:
            entries = {name: package.read(name) for name in package.namelist()}
        entries[path] = data
        with ZipFile(archive, "w") as package:
            for name, value in entries.items():
                package.writestr(name, value)
        sums = archive.parent / "SHA256SUMS"
        sums.write_text(sums.read_text().replace(digest, hashlib.sha256(archive.read_bytes()).hexdigest()))
        with self.assertRaisesRegex(ValueError, error):
            prepare(self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def test_changed_reference_blocks_release(self):
        self.check_changed_file_rejected("linux-x64", "goodwen/references/automation.md", b"older instructions", "共用技能")

    def test_stale_submission_version_blocks_release(self):
        self.check_changed_file_rejected("chatgpt", "plugin.json", b'{"version":"0.0.0"}', "内嵌版本")

    def test_changed_connector_configuration_blocks_release(self):
        self.check_changed_file_rejected("workbuddy", "mcp.json", b"{}", "平台文件")

    def test_missing_doubao_package_blocks_release(self):
        self.archives["doubao"].unlink()
        with self.assertRaisesRegex(ValueError, "制品清单"):
            prepare(self.artifacts, self.output)

    def test_doubao_checksum_mismatch_blocks_release(self):
        with self.archives["doubao"].open("ab") as stream:
            stream.write(b"unexpected")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            prepare(self.artifacts, self.output)

    def test_replaced_doubao_skill_blocks_release_even_with_matching_checksum(self):
        original = (ROOT / "skills/goodwen/SKILL.md").read_bytes()
        self.check_changed_file_rejected("doubao", "skills/goodwen/SKILL.md", original, "共用技能")

    def test_oversized_doubao_entry_blocks_release(self):
        self.check_changed_file_rejected("doubao", "skills/goodwen/SKILL.md", b"a" * (2 * 1024**2 + 1), "单文件")
