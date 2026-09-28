"""Local JSON settings; relative paths are anchored to the repository root."""

from dataclasses import dataclass
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    data_root: Path = PROJECT_ROOT / "data"
    ffmpeg_path: str = "ffmpeg"
    ffprobe_path: str = "ffprobe"


def load_settings(project_root: Path = PROJECT_ROOT) -> Settings:
    config_file = project_root / "config.local.json"
    values = {}
    if config_file.exists():
        try:
            values = json.loads(config_file.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            raise ValueError("Cannot read config.local.json as JSON.") from exc
    allowed = {"data_root", "ffmpeg_path", "ffprobe_path"}
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError("Configuration must be an object with supported settings only.")
    if any(not isinstance(value, str) or not value.strip() or "\x00" in value
           for value in values.values()):
        raise ValueError("Configuration values must be nonempty path strings.")

    def local_path(value: str) -> Path:
        path = Path(value)
        if path.drive and not path.is_absolute():
            raise ValueError("Drive-relative paths are not supported.")
        return (path if path.is_absolute() else project_root / path).resolve()

    def tool_path(key: str, default: str) -> str:
        value = values.get(key, default)
        # Bare executable names are searched on PATH; paths are repository-relative.
        if "/" in value or "\\" in value or Path(value).drive:
            return str(local_path(value))
        return value

    return Settings(
        data_root=local_path(values.get("data_root", "data")),
        ffmpeg_path=tool_path("ffmpeg_path", "ffmpeg"),
        ffprobe_path=tool_path("ffprobe_path", "ffprobe"),
    )
