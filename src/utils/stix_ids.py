"""STIX object ID helpers aligned with the threat-intel spec."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import yaml

OASIS_NAMESPACE = uuid.UUID("00abedb4-aa42-466c-9c01-fed23315a9b7")
REGISTRY_NAME = "stix-ids.yaml"
UUID4_RE_VERSION = 4


def jcs(obj: Any) -> str:
    """RFC 8785-style canonical JSON used by the spec dedup-key algorithm."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def dedup_wire_id(stix_type: str, contributing: dict[str, Any]) -> str:
    """Return `<type>--UUIDv5(OASIS, JCS(contributing))`."""
    return f"{stix_type}--{uuid.uuid5(OASIS_NAMESPACE, jcs(contributing))}"


def attack_pattern_id(source_name: str, external_id: str) -> str:
    """Spec §12.5.1 / ADR-023: attack-pattern dedup key is (source_name, external_id)."""
    return dedup_wire_id(
        "attack-pattern",
        {"external_id": external_id, "source_name": source_name},
    )


def course_of_action_id(*, name: str, x_mitre_id: str | None = None) -> str:
    """Spec §12.5.1: course-of-action uses x_mitre_id, otherwise normalized name."""
    if x_mitre_id:
        contributing = {"x_mitre_id": x_mitre_id}
    else:
        contributing = {"name": name.lower().strip()}
    return dedup_wire_id("course-of-action", contributing)


def registry_path(data_dir: Path | None = None) -> Path:
    if data_dir is None:
        cwd_reg = Path.cwd() / "registry"
        repo_reg = Path(__file__).resolve().parents[2] / "registry"
        if cwd_reg.is_dir() or (Path.cwd() / "data").is_dir():
            data_dir = cwd_reg
        else:
            data_dir = repo_reg
    return Path(data_dir) / REGISTRY_NAME


def load_registry(path: Path | None = None) -> dict[str, str]:
    path = path or registry_path()
    if not path.exists():
        return {}
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    ids = raw.get("ids", raw)
    if not isinstance(ids, dict):
        raise ValueError(f"{path} must contain an 'ids' mapping")
    return {str(k): str(v) for k, v in ids.items()}


def dump_registry(ids: dict[str, str], path: Path | None = None) -> None:
    path = path or registry_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ids": {key: ids[key] for key in sorted(ids)},
    }
    header = (
        "# Stable UUIDv4 registry for STIX objects whose spec wire ID is UUIDv4.\n"
        "# Keys are type plus framework identifier, or relationship type plus both ends.\n"
        "# Do not change an existing value. Add missing keys with `fist allocate-ids`.\n"
    )
    path.write_text(
        header + yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def is_uuid4(value: str) -> bool:
    try:
        parsed = uuid.UUID(value)
    except ValueError:
        return False
    return parsed.version == UUID4_RE_VERSION


class IdRegistry:
    """Stable UUIDv4 registry keyed by object type and framework identifier."""

    def __init__(
        self,
        path: Path | None = None,
        *,
        allocate: bool = False,
    ):
        self.path = path or registry_path()
        self.allocate = allocate
        self.ids = load_registry(self.path)
        self.missing: list[str] = []
        self.dirty = False

    def uuid4_for(self, key: str) -> str:
        current = self.ids.get(key)
        if current:
            uuid_part = current.split("--", 1)[-1]
            if not is_uuid4(uuid_part):
                raise ValueError(f"registry value for {key!r} is not UUIDv4: {current}")
            return uuid_part
        if not self.allocate:
            self.missing.append(key)
            return "00000000-0000-4000-8000-000000000000"
        value = str(uuid.uuid4())
        self.ids[key] = value
        self.dirty = True
        return value

    def stix_id(self, stix_type: str, key: str) -> str:
        return f"{stix_type}--{self.uuid4_for(key)}"

    def save_if_needed(self) -> None:
        if self.dirty:
            dump_registry(self.ids, self.path)
            self.dirty = False

    def raise_if_missing(self) -> None:
        if self.missing:
            missing = ", ".join(sorted(set(self.missing)))
            raise FileNotFoundError(
                "STIX ID registry is missing entries: "
                f"{missing}. Run `fist allocate-ids` to assign new UUIDv4 values."
            )
