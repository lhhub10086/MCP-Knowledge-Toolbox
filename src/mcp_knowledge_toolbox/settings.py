from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _simple_yaml(text: str) -> dict[str, Any]:
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]
    last_key: dict[int, str] = {}
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if line.startswith("- "):
            value = _parse_scalar(line[2:].strip())
            if isinstance(parent, list):
                parent.append(value)
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value == "":
            container: Any = [] if key.endswith("paths") or key in {"allowed_paths"} else {}
            parent[key] = container
            stack.append((indent, container))
            last_key[indent] = key
        else:
            parent[key] = _parse_scalar(value)
    return root


def _parse_scalar(value: str) -> Any:
    value = value.strip().strip('"').strip("'")
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if value.lower() in {"none", "null"}:
        return None
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def _load_yaml(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml

        return yaml.safe_load(text) or {}
    except Exception:
        return _simple_yaml(text)


@dataclass
class Settings:
    project_root: Path
    config_path: Path | None = None
    server: dict[str, Any] = field(default_factory=dict)
    storage: dict[str, Any] = field(default_factory=dict)
    parser: dict[str, Any] = field(default_factory=dict)
    chunking: dict[str, Any] = field(default_factory=dict)
    retrieval: dict[str, Any] = field(default_factory=dict)
    llm: dict[str, Any] = field(default_factory=dict)
    security: dict[str, Any] = field(default_factory=dict)
    cache: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def load(cls, config_path: str | Path | None = None) -> "Settings":
        root = Path(__file__).resolve().parents[2]
        path = Path(config_path) if config_path else root / "configs" / "default.yaml"
        if not path.is_absolute():
            path = root / path
        data = _load_yaml(path) if path.exists() else {}
        settings = cls(project_root=root, config_path=path)
        for key in ("server", "storage", "parser", "chunking", "retrieval", "llm", "security", "cache"):
            setattr(settings, key, data.get(key, {}))
        settings.ensure_dirs()
        return settings

    def path(self, value: str | Path) -> Path:
        p = Path(value)
        return p if p.is_absolute() else self.project_root / p

    @property
    def sqlite_path(self) -> Path:
        return self.path(self.storage.get("sqlite_path", "data/index/metadata.db"))

    @property
    def index_dir(self) -> Path:
        return self.path(self.storage.get("index_dir", "data/index"))

    @property
    def parsed_dir(self) -> Path:
        return self.path(self.storage.get("parsed_dir", "data/parsed"))

    @property
    def eval_dir(self) -> Path:
        return self.path("data/eval")

    @property
    def allowed_paths(self) -> list[Path]:
        values = self.security.get("allowed_paths", ["data/raw", "data/parsed"])
        return [self.path(v).resolve() for v in values]

    def ensure_dirs(self) -> None:
        for key in ("raw_dir", "parsed_dir", "index_dir"):
            Path(self.path(self.storage.get(key, f"data/{key.removesuffix('_dir')}"))).mkdir(parents=True, exist_ok=True)
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)

