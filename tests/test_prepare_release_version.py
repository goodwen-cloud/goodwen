import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.prepare_release_version import LOCK, PLATFORM_METADATA, RUNTIME, prepare_version


class ReleaseVersionTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "--quiet")
        for path in (LOCK, *PLATFORM_METADATA):
            self.write(path, '{"version": "0.1.6"}\n')
        self.write(RUNTIME, '__version__ = "0.1.6"\n')
        self.write("skills/goodwen/SKILL.md", "Goodwen\n")
        self.commit()
        self.git("tag", "v0.1.6")

    def git(self, *command):
        return subprocess.check_output(
            ["git", "-c", "user.name=Release test", "-c", "user.email=release@example.test",
             "-c", "commit.gpgsign=false", *command],
            cwd=self.root, text=True,
        )

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def commit(self):
        self.git("add", "--all")
        self.git("commit", "--quiet", "-m", "Release fixture")

    def assert_version(self, version):
        for path in (LOCK, *PLATFORM_METADATA):
            self.assertEqual(json.loads((self.root / path).read_text(encoding="utf-8"))["version"], version)
        self.assertEqual((self.root / RUNTIME).read_text(encoding="utf-8"), f'__version__ = "{version}"\n')

    def test_skip_unshipped_changes_and_release_changed_skill_once(self):
        self.write("README.md", "Repository overview\n")
        self.commit()
        self.assertEqual(prepare_version("v0.1.6", self.root), "")
        self.assertEqual(self.git("status", "--porcelain"), "")

        self.write("skills/goodwen/SKILL.md", "Updated Goodwen guidance\n")
        self.commit()
        self.assertEqual(prepare_version("v0.1.6", self.root), "0.1.7")
        self.assert_version("0.1.7")
        self.commit()
        self.assertEqual(prepare_version("v0.1.6", self.root), "0.1.7")
        self.assertEqual(self.git("status", "--porcelain"), "")

        self.git("tag", "v0.1.7")
        self.assertEqual(prepare_version("v0.1.7", self.root), "")

    def test_keep_explicit_new_minor_version(self):
        self.write(LOCK, '{"version": "0.2.0"}\n')
        self.commit()
        self.assertEqual(prepare_version("v0.1.6", self.root), "0.2.0")
        self.assert_version("0.2.0")

    def test_submission_changes_trigger_a_single_shared_version(self):
        paths = ("packages/chatgpt/mcp.json", "packages/workbuddy/mcp.json",
                 "packages/doubao/mcp.json", "tools/build_agent_packages.py")
        for patch, path in enumerate(paths, start=7):
            with self.subTest(path=path):
                self.write(path, "updated\n")
                self.commit()
                version = f"0.1.{patch}"
                self.assertEqual(prepare_version(f"v0.1.{patch - 1}", self.root), version)
                self.assert_version(version)
                self.commit()
                self.git("tag", "v" + version)
                self.assertEqual(prepare_version("v" + version, self.root), "")
