"""Local JSON settings; relative paths are anchored to the repository root."""

from dataclasses import dataclass
import json
import math
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    data_root: Path = PROJECT_ROOT / "data"
    ffmpeg_path: str = "ffmpeg"
    ffprobe_path: str = "ffprobe"
    max_audio_bytes: int = 1024 * 1024 * 1024
    max_image_bytes: int = 20 * 1024 * 1024
    max_images: int = 20
    max_upload_bytes: int = 2 * 1024 * 1024 * 1024
    quiet_threshold_db: float = -40.0
    minimum_quiet_seconds: float = 1.0
    target_segment_seconds: float = 1500.0
    segment_window_min_seconds: float = 1200.0
    segment_window_max_seconds: float = 1620.0
    overlap_seconds: float = 5.0

    def __post_init__(self):
        for key in SEGMENTATION_KEYS:
            value = getattr(self, key)
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("Segmentation settings must be finite numbers.")
        if not -90 <= self.quiet_threshold_db <= -10:
            raise ValueError("quiet_threshold_db must be between -90 and -10 dBFS.")
        if not 0.1 <= self.minimum_quiet_seconds <= 60:
            raise ValueError("minimum_quiet_seconds must be between 0.1 and 60 seconds.")
        if not (1 <= self.segment_window_min_seconds <= self.target_segment_seconds
                <= self.segment_window_max_seconds <= 86400):
            raise ValueError("Segment window must satisfy 1 <= minimum <= target <= maximum <= 86400 seconds.")
        if not 0 <= self.overlap_seconds <= 60:
            raise ValueError("overlap_seconds must be between 0 and 60 seconds.")


SEGMENTATION_KEYS = {"quiet_threshold_db", "minimum_quiet_seconds", "target_segment_seconds",
                     "segment_window_min_seconds", "segment_window_max_seconds", "overlap_seconds"}


def load_settings(project_root: Path = PROJECT_ROOT) -> Settings:
    config_file = project_root / "config.local.json"
    values = {}
    if config_file.exists():
        try:
            values = json.loads(config_file.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            raise ValueError("Cannot read config.local.json as JSON.") from exc
    path_keys = {"data_root", "ffmpeg_path", "ffprobe_path"}
    limit_keys = {"max_audio_bytes", "max_image_bytes", "max_images", "max_upload_bytes"}
    allowed = path_keys | limit_keys | SEGMENTATION_KEYS
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError("Configuration must be an object with supported settings only.")
    if any(not isinstance(value, str) or not value.strip() or "\x00" in value
           for key, value in values.items() if key in path_keys):
        raise ValueError("Configuration values must be nonempty path strings.")
    for key in limit_keys & values.keys():
        minimum = 0 if key == "max_images" else 1
        if type(values[key]) is not int or values[key] < minimum:
            raise ValueError("Upload limits must be integers with valid positive sizes or a nonnegative image count.")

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
        **{key: values[key] for key in limit_keys & values.keys()},
        **{key: values[key] for key in SEGMENTATION_KEYS & values.keys()},
    )
