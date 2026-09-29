"""Exclusive session storage and original-byte preservation under the data root."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
from threading import Lock
import unicodedata
from uuid import uuid4

from app.config import Settings

LECTURE_ID = re.compile(r"^[0-9a-f]{32}$")
RESERVED_NAME = re.compile(r"^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])$", re.I)
# Serialize wall-clock edits with the upload's final probe publication. Audio actions
# separately use the application processing lock to prevent stale session writes.
START_METADATA_LOCK = Lock()


class UploadError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


def _is_link(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def safe_path(root: Path, *parts: str) -> Path:
    root = root.resolve()
    path = root
    for part in parts:
        if not part or part in {".", ".."} or any(char in part for char in "/\\:"):
            raise UploadError(503, "Unsafe local storage path.")
        path /= part
        if _is_link(path) or not path.resolve().is_relative_to(root):
            raise UploadError(503, "Unsafe local storage path. Check data-directory links.")
    return path


def sanitize_filename(filename: str) -> str:
    filename = unicodedata.normalize("NFKC", filename)
    if (not filename or len(filename) > 255 or ".." in filename
            or any(char in filename for char in "/\\:")
            or any(ord(char) < 32 or ord(char) == 127 for char in filename)
            or re.search(r"%(?:2e|2f|5c|00)", filename, re.I)):
        raise UploadError(422, "Filename must be a safe leaf name, without paths or traversal.")
    if RESERVED_NAME.fullmatch(filename.split(".")[0].rstrip(" ")):
        raise UploadError(422, "Windows reserved filenames are not supported.")
    suffix = Path(filename).suffix.lower()
    stem = filename[:-len(suffix)] if suffix else filename
    stem = re.sub(r"[^\w .()-]", "_", stem).strip(" .")[:100].rstrip(" .")
    if not stem or RESERVED_NAME.fullmatch(stem.split(".")[0].rstrip(" ")):
        raise UploadError(422, "Filename has no usable safe name.")
    return stem + suffix


def _check_cleanup_tree(path: Path) -> None:
    # Check the complete owned tree before any recursive deletion. Never follow
    # symbolic links or Windows junctions, even if they lead elsewhere in data/.
    if _is_link(path):
        raise UploadError(503, "Incomplete upload cleanup refused an unsafe storage link.")
    if path.is_dir():
        for child in path.iterdir():
            _check_cleanup_tree(child)


class SessionWriter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.root = settings.data_root.resolve()
        self.lecture_id = uuid4().hex
        self.path = safe_path(self.root, "lectures", self.lecture_id)
        self.file = None
        self.committed = False
        self.audio = None
        self.images = []
        self.used_image_names = set()
        safe_path(self.root, "lectures").mkdir(parents=True, exist_ok=True)
        # Ownership is established only by exclusive directory creation. A
        # collision is an error; an existing lecture is never reused or removed.
        try:
            self.path.mkdir(exist_ok=False)
        except FileExistsError as exc:
            raise UploadError(409, "Lecture identifier collision. Retry the upload.") from exc
        try:
            for folder in ("audio", "images"):
                safe_path(self.root, "lectures", self.lecture_id, "original", folder).mkdir(parents=True)
        except BaseException:
            self.abort()
            raise

    def begin_file(self, kind: str, name: str, content_type: str, original_filename: str | None = None):
        if kind == "audio" and self.audio is not None:
            raise UploadError(422, "Exactly one audio file is required.")
        if kind == "images":
            if len(self.images) >= self.settings.max_images:
                raise UploadError(413, "Too many image files.")
            stem, suffix = Path(name).stem, Path(name).suffix
            candidate, number = name, 2
            while candidate.casefold() in self.used_image_names:
                candidate = f"{stem}_{number}{suffix}"
                number += 1
            name = candidate
            self.used_image_names.add(name.casefold())
        folder = "audio" if kind == "audio" else "images"
        path = safe_path(self.root, "lectures", self.lecture_id, "original", folder, name)
        self.file = path.open("xb")
        self.kind = kind
        self.record = {"filename": name, "size_bytes": 0, "content_type": content_type}
        if kind == "images":
            self.record["original_filename"] = original_filename or name
        self.digest = hashlib.sha256()

    def write_file(self, data: bytes):
        limit = self.settings.max_audio_bytes if self.kind == "audio" else self.settings.max_image_bytes
        if self.record["size_bytes"] + len(data) > limit:
            raise UploadError(413, f"{self.kind} file exceeds its configured byte limit.")
        self.file.write(data)
        self.record["size_bytes"] += len(data)
        self.digest.update(data)

    def end_file(self):
        self.file.close()
        self.file = None
        if self.record["size_bytes"] == 0:
            raise UploadError(422, "Uploaded files must not be empty.")
        self.record["sha256"] = self.digest.hexdigest()
        if self.kind == "audio":
            self.audio = self.record
        else:
            self.images.append(self.record)

    def commit(self, course_name: str, lecture_date: str) -> dict:
        if self.audio is None:
            raise UploadError(422, "Exactly one audio file is required.")
        from app.images import read_image_metadata

        image_metadata = [read_image_metadata(
            safe_path(self.root, "lectures", self.lecture_id, "original", "images", image["filename"]),
            image, f"img_{index:03d}",
        ) for index, image in enumerate(self.images, 1)]
        session = {
            "schema_version": 1, "lecture_id": self.lecture_id,
            "course_name": course_name, "lecture_date": lecture_date,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "original_audio_filename": self.audio["filename"],
            "uploaded_image_filenames": [image["filename"] for image in self.images],
            "processing_status": "uploaded", "media_validation": "pending", "errors": [],
            "uploaded_files": {"audio": self.audio, "images": self.images},
            "image_metadata": image_metadata,
        }
        from app.start_time import initial_start_time
        session["audio_start_time"] = initial_start_time(session)
        from app.visual_parts import with_visual_part_mapping
        session = with_visual_part_mapping(session)
        pending = safe_path(self.root, "lectures", self.lecture_id, "session.pending.json")
        final = safe_path(self.root, "lectures", self.lecture_id, "session.json")
        with pending.open("x", encoding="utf-8") as stream:
            json.dump(session, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        if final.exists():
            raise UploadError(409, "Session metadata already exists.")
        pending.rename(final)
        self.committed = True
        return session

    def abort(self):
        if self.file is not None:
            self.file.close()
            self.file = None
        if self.committed:
            return
        path = safe_path(self.root, "lectures", self.lecture_id)
        if not path.exists():
            return
        # A published session is accepted, even if the request disconnected just
        # after publication. Never delete accepted original files automatically.
        if (path / "session.json").exists():
            return
        _check_cleanup_tree(path)
        shutil.rmtree(path)


def read_session(settings: Settings, lecture_id: str) -> dict:
    if not LECTURE_ID.fullmatch(lecture_id):
        raise UploadError(404, "Lecture not found.")
    path = safe_path(settings.data_root, "lectures", lecture_id, "session.json")
    try:
        session = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise UploadError(404, "Lecture not found.") from exc
    except (OSError, ValueError) as exc:
        raise UploadError(503, "Session metadata is unavailable or invalid.") from exc
    if not isinstance(session, dict) or session.get("lecture_id") != lecture_id:
        raise UploadError(503, "Session metadata is invalid.")
    if "audio_start_time" not in session:
        # Add a view for older sessions, without writing during a GET request.
        from app.start_time import initial_start_time
        session["audio_start_time"] = initial_start_time(session)
    from app.visual_parts import with_visual_part_mapping
    return with_visual_part_mapping(session)


def save_probe(settings: Settings, session: dict, probe: dict) -> dict:
    """Replace metadata only after upload acceptance; originals are never opened."""
    with START_METADATA_LOCK:
        # A user may have edited start time while the accepted upload was probing.
        current = read_session(settings, session["lecture_id"])
        return _save_probe(settings, current, probe)


def _save_probe(settings: Settings, session: dict, probe: dict) -> dict:
    updated = {**session, "audio_probe": probe,
               "media_validation": "probed" if probe["success"] else "failed",
               "processing_status": "probed" if probe["success"] else "probe_failed",
               "errors": [] if probe["success"] else [probe["error"]]}
    from app.start_time import with_candidates
    updated["audio_start_time"] = with_candidates(updated)
    from app.visual_parts import with_visual_part_mapping
    updated = with_visual_part_mapping(updated)
    pending = safe_path(settings.data_root, "lectures", session["lecture_id"], "probe.pending.json")
    final = safe_path(settings.data_root, "lectures", session["lecture_id"], "session.json")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    pending.replace(final)
    return updated


def save_audio_start_time(settings: Settings, lecture_id: str, time_value: str | None,
                          date_value: str | None, offset_value: str | None) -> dict:
    from app.start_time import user_start_time

    with START_METADATA_LOCK:
        session = read_session(settings, lecture_id)
        result = user_start_time(session, time_value, date_value, offset_value)
        updated = {**session, "audio_start_time": result}
        if session["audio_start_time"] == result:
            return updated
        from app.visual_parts import with_visual_part_mapping
        updated = with_visual_part_mapping(updated)
        pending = safe_path(settings.data_root, "lectures", lecture_id, "start-time.pending.json")
        final = safe_path(settings.data_root, "lectures", lecture_id, "session.json")
        with pending.open("x", encoding="utf-8") as stream:
            json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        pending.replace(final)
        return updated


def save_visual_clock_offset(settings: Settings, lecture_id: str, seconds: int) -> dict:
    from app.clock_offset import user_clock_correction

    with START_METADATA_LOCK:
        session = read_session(settings, lecture_id)
        updated = user_clock_correction(session, seconds)
        from app.visual_parts import with_visual_part_mapping
        updated = with_visual_part_mapping(updated)
        if updated == session:
            return updated
        pending = safe_path(settings.data_root, "lectures", lecture_id, "clock-offset.pending.json")
        final = safe_path(settings.data_root, "lectures", lecture_id, "session.json")
        with pending.open("x", encoding="utf-8") as stream:
            json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        pending.replace(final)
        return updated


def save_processing(settings: Settings, session: dict, processing: dict) -> dict:
    updated = {**session, "audio_processing": processing,
               "processing_status": "processing" if processing["status"] == "running" else
                   "normalization_not_needed" if processing["status"] == "not_needed" else
                   "processed" if processing.get("success") else "processing_failed",
               "errors": [] if processing.get("success") or processing["status"] == "running"
                   else [processing["error"]]}
    from app.visual_parts import with_visual_part_mapping
    updated = with_visual_part_mapping(updated)
    pending = safe_path(settings.data_root, "lectures", session["lecture_id"], "processing.pending.json")
    final = safe_path(settings.data_root, "lectures", session["lecture_id"], "session.json")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    pending.replace(final)
    return updated


def save_segmentation(settings: Settings, session: dict, analysis: dict) -> dict:
    # Keep probe, normalization decisions, and their downloads independent.
    updated = {**session, "audio_segmentation": analysis}
    from app.visual_parts import with_visual_part_mapping
    updated = with_visual_part_mapping(updated)
    pending = safe_path(settings.data_root, "lectures", session["lecture_id"], "segmentation.pending.json")
    final = safe_path(settings.data_root, "lectures", session["lecture_id"], "session.json")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    pending.replace(final)
    return updated


def save_exports(settings: Settings, session: dict, exports: dict) -> dict:
    updated = {**session, "audio_exports": exports}
    from app.visual_parts import with_visual_part_mapping
    updated = with_visual_part_mapping(updated)
    pending = safe_path(settings.data_root, "lectures", session["lecture_id"], "exports.pending.json")
    final = safe_path(settings.data_root, "lectures", session["lecture_id"], "session.json")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(updated, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    pending.replace(final)
    return updated
