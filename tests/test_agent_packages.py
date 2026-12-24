import hashlib
import json
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image
import yaml

from tools.build_agent_packages import build_packages, doubao_skill, shared_files, validate_doubao


ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def test_packages_include_only_their_own_files_and_referenced_skill_material(self):
        common = {
            "skills/goodwen/SKILL.md",
            "skills/goodwen/references/automation.md",
            "skills/goodwen/references/interactions.md",
            "skills/goodwen/references/processing.md",
        }
        platform_files = {
            "chatgpt": {"plugin.json", "mcp.json", "assets/icon.png"},
            "workbuddy": {"connector-meta.json", "mcp.json", "icon.png"},
            "doubao": {"plugin.json", "mcp.json", "com.doubao/assets/plugin-icon.png"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            builds = build_packages(target)
            self.assertEqual({meta["platform"] for _, meta in builds}, set(platform_files))
            sums = {}
            for archive, metadata in builds:
                platform = metadata["platform"]
                with self.subTest(platform=platform), ZipFile(archive) as package:
                    config = json.loads(package.read("mcp.json"))
                    self.assertEqual(config["mcpServers"]["goodwen"]["url"], "https://goodwen.cc/mcp")
                    skill = common
                    if platform == "doubao":
                        skill = {"skills/goodwen/SKILL.md", "skills/goodwen/references/processing.md"}
                        self.check_doubao(package, config)
                    self.assertCountEqual(package.namelist(), skill | platform_files[platform])
                    for name in skill:
                        if platform == "doubao" and name.endswith("/SKILL.md"):
                            continue
                        self.assertEqual(package.read(name), (ROOT / name).read_bytes())
                    for name in platform_files[platform]:
                        self.assertEqual(package.read(name), (ROOT / "packages" / platform / name).read_bytes())
                sums[archive.name] = hashlib.sha256(archive.read_bytes()).hexdigest()
            for line in (target / "SHA256SUMS").read_text().splitlines():
                digest, name = line.split()
                self.assertEqual(sums.pop(name), digest)
            self.assertFalse(sums)

    def check_doubao(self, package, config):
        self.assertEqual(config, {"mcpServers": {"goodwen": {
            "type": "streamable-http", "url": "https://goodwen.cc/mcp",
        }}})
        plugin = json.loads(package.read("plugin.json"))
        display = plugin["extensions"]["com.doubao"]
        self.assertEqual(display["privacyPolicyUrl"], "https://goodwen.cc/privacy")
        self.assertEqual(display["mcpServers"].keys(), config["mcpServers"].keys())
        with Image.open(BytesIO(package.read(display["icon"].removeprefix("./")))) as icon:
            self.assertEqual(icon.size, (512, 512))
            self.assertEqual(icon.format, "PNG")
        _, header, body = package.read("skills/goodwen/SKILL.md").decode().split("---", 2)
        meta = yaml.safe_load(header)
        self.assertEqual(meta["name"], "goodwen")
        self.assertEqual(meta["description"], plugin["description"])
        self.assertEqual(meta["metadata"]["display_name"], "Goodwen")
        self.assertEqual(meta["metadata"]["display_description"], display["displayDescription"]["zh"])
        for text in ("workspace_list", "questionnaire_draft_create", "questionnaire_draft_update",
                     "review_url", "distribution_public_link_create", "share_url", "result_get",
                     "next_cursor", "references/processing.md", "错误恢复"):
            self.assertIn(text, body)
        for text in ("scripts/run", "ChatGPT", "WorkBuddy", "局域网", "references/automation.md", "Dots"):
            self.assertNotIn(text, body)

    def test_doubao_config_rejects_wrong_transport_auth_and_display_fields(self):
        base = ROOT / "packages/doubao"
        for field, value in (("type", "streamableHttp"), ("headers", {}), ("timeout", 30000),
                             ("isMinorIncluded", False), ("isMinorIncluded", "unknown"),
                             ("displayName", {"zh": " "}), ("displayDescription", {"zh": "a" * 1025}),
                             ("mcpServers", {}), ("icon", "../icon.png")):
            with self.subTest(field=field, value=value):
                plugin = json.loads((base / "plugin.json").read_bytes())
                config = json.loads((base / "mcp.json").read_bytes())
                if field in ("type", "headers", "timeout"):
                    config["mcpServers"]["goodwen"][field] = value
                else:
                    plugin["extensions"]["com.doubao"][field] = value
                with self.assertRaises(ValueError):
                    validate_doubao(plugin, config)

    def test_doubao_minor_declaration_is_never_inferred(self):
        base = ROOT / "packages/doubao"
        plugin = json.loads((base / "plugin.json").read_bytes())
        config = json.loads((base / "mcp.json").read_bytes())
        display = plugin["extensions"]["com.doubao"]
        display.pop("isMinorIncluded", None)
        validate_doubao(plugin, config)
        self.assertNotIn("isMinorIncluded", display)
        for value in ("true", "false"):
            display["isMinorIncluded"] = value
            validate_doubao(plugin, config)
            self.assertEqual(display["isMinorIncluded"], value)

    def test_doubao_tracks_shared_edits_and_rejects_missing_sections(self):
        base = ROOT / "packages/doubao"
        plugin = json.loads((base / "plugin.json").read_bytes())
        intro = (base / "intro.md").read_bytes()
        shared = shared_files()
        path = "skills/goodwen/SKILL.md"
        shared[path] = shared[path].replace(b"workspace_list", b"updated_workspace_list")
        self.assertIn(b"updated_workspace_list", doubao_skill(shared, intro, plugin)[path])
        shared[path] = shared[path].replace("## 人工审核和发放".encode(), b"## other")
        with self.assertRaisesRegex(ValueError, "人工审核和发放"):
            doubao_skill(shared, intro, plugin)
