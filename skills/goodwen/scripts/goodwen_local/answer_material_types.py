from __future__ import annotations

from pathlib import PurePosixPath
from typing import Any, Mapping


MATERIAL_QUESTION_TYPES = ("attachment", "recording")
ATTACHMENT_FORMATS = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}
ATTACHMENT_ATTRS = frozenset({"formats", "min_files", "max_files", "max_file_mb"})
RECORDING_ATTRS = frozenset({"mode", "max_recording_minutes", "prompt_audio"})
PROMPT_AUDIO_SUFFIXES = frozenset({".mp3", ".m4a", ".wav", ".ogg", ".webm"})
MAX_ATTACHMENT_MB = 20
MAX_RECORDING_BYTES = 48 * 1024 * 1024


def _integer(value: Any, field: str, minimum: int, maximum: int) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{field} 必须是 {minimum} 至 {maximum} 的整数")
    return value


def material_config(qtype: str, attrs: Mapping[str, Any]) -> dict[str, Any]:
    if qtype == "attachment":
        if RECORDING_ATTRS.intersection(attrs):
            raise ValueError("附件提交题不使用录制设置")
        raw = attrs.get("formats")
        if isinstance(raw, str):
            raw = raw.split("|")
        if not isinstance(raw, list) or not raw or not all(isinstance(item, str) for item in raw):
            raise ValueError("formats 须列出允许的附件格式，以 | 分隔")
        formats = list(dict.fromkeys(item.strip().lower().replace("jpeg", "jpg") for item in raw))
        if any(item not in ATTACHMENT_FORMATS for item in formats):
            raise ValueError("附件格式须为 PDF、DOCX、JPG、PNG 或 WebP")
        maximum = _integer(attrs.get("max_files", 1), "max_files", 1, 10)
        return {
            "formats": formats,
            "min_files": _integer(attrs.get("min_files", 1), "min_files", 1, maximum),
            "max_files": maximum,
            "max_file_mb": _integer(attrs.get("max_file_mb", 10), "max_file_mb", 1, MAX_ATTACHMENT_MB),
        }

    if ATTACHMENT_ATTRS.intersection(attrs):
        raise ValueError("现场音视频作答题不使用附件设置")
    mode = attrs.get("mode")
    if mode not in ("audio", "video"):
        raise ValueError("mode 须为 audio 或 video")
    minutes = _integer(attrs.get("max_recording_minutes"), "max_recording_minutes", 2, 5)
    prompt = attrs.get("prompt_audio")
    if prompt is not None and (
        not isinstance(prompt, str) or not prompt.startswith("./assets/")
        or ".." in PurePosixPath(prompt).parts or "\\" in prompt
        or PurePosixPath(prompt).suffix.lower() not in PROMPT_AUDIO_SUFFIXES
    ):
        raise ValueError("prompt_audio 须为 ./assets/ 下的语音文件路径")
    return {"mode": mode, "max_recording_minutes": minutes, **({"prompt_audio": prompt} if prompt else {})}


def material_questions(spec: Mapping[str, Any] | None) -> frozenset[tuple[str, str]]:
    return frozenset(
        (q["qid"], q["type"])
        for q in (spec or {}).get("questions", []) if q.get("type") in MATERIAL_QUESTION_TYPES
    )
