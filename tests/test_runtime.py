import io
import json
import logging
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import PROJECT_ROOT, Settings, load_settings
from app.logging_setup import EventFormatter, configure_logging, event
from app.main import create_app
from app.runtime import main
from app.storage import read_session
import test_archives
from test_uploads import AUDIO, FIELDS


READY = {"status": "ok", "app": "recora", "python": {"supported": True},
         "ffmpeg": {"available": True}, "ffprobe": {"available": True},
         "data": {"writable": True}}


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.settings = Settings(data_root=self.root / "data", log_dir=self.root / "logs")

    def start_logging(self, settings=None):
        names = ("recora", "uvicorn", "uvicorn.error", "uvicorn.access")
        old = {name: (logging.getLogger(name).handlers[:], logging.getLogger(name).level,
                      logging.getLogger(name).propagate) for name in names}
        self.enterContext(patch("sys.stderr", new_callable=io.StringIO))
        handlers = configure_logging(settings or self.settings)

        def restore():
            for handler in handlers:
                handler.close()
            for name, (saved, level, propagate) in old.items():
                logger = logging.getLogger(name)
                logger.handlers = saved
                logger.setLevel(level)
                logger.propagate = propagate
        self.addCleanup(restore)
        return handlers

    def upload(self, client):
        with patch("app.uploads.probe_audio", return_value={
                "status": "failed", "success": False, "error": "Fixture media", "media_metadata": None}):
            response = client.post("/api/lectures", data=FIELDS,
                                   files={"audio": ("private-lecture.wav", AUDIO, "audio/wav")})
        self.assertEqual(response.status_code, 201)
        return response.json()

    def test_paths_and_loaded_configuration_survive_working_directory_changes(self):
        (self.root / "config.local.json").write_text(json.dumps({"data_root": "media", "log_dir": "events",
            "ffmpeg_path": "tools/ffmpeg.exe", "host": "127.0.0.1", "port": 8123}), encoding="utf-8")
        old_cwd = Path.cwd()
        try:
            os.chdir(self.root)
            loaded = load_settings()
            configured = load_settings(self.root)
            direct = Settings(data_root=Path("data"), log_dir=Path("logs"))
            os.chdir(self.root.parent)
            self.assertEqual(load_settings(), loaded)
            self.assertEqual(configured.data_root, (self.root / "media").resolve())
            self.assertEqual(configured.log_dir, (self.root / "events").resolve())
            self.assertEqual(configured.ffmpeg_path, str((self.root / "tools/ffmpeg.exe").resolve()))
            self.assertEqual(configured.port, 8123)
            self.assertEqual(direct.data_root, (PROJECT_ROOT / "data").resolve())
            self.assertTrue(direct.log_dir.is_absolute())
        finally:
            os.chdir(old_cwd)

    def test_runtime_settings_reject_invalid_binding_and_unbounded_logs(self):
        for invalid in ({"host": "private/path"}, {"host": 1234}, {"port": 0}, {"port": True}, {"port": 65536},
                        {"log_max_bytes": 0}, {"log_backup_count": 0}, {"log_backup_count": 21}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                Settings(**invalid)

    @patch("app.diagnostics.shutil.which", return_value=None)
    def test_missing_tools_allow_startup_health_ui_and_safe_not_ready(self, _which):
        self.start_logging()
        with TestClient(create_app(self.settings)) as client:
            self.assertEqual(client.get("/health").json(), {"status": "ok", "app": "recora"})
            self.assertEqual(client.get("/").status_code, 200)
            response = client.get("/ready")
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertFalse(response.json()["checks"]["ffmpeg"])
            self.assertNotIn(str(self.root), response.text)
        records = [json.loads(line) for line in (self.settings.log_dir / "recora.log").read_text().splitlines()]
        failures = [r["dependency"] for r in records if r["event"] == "critical_dependency_failure"]
        self.assertEqual(failures, ["ffmpeg", "ffprobe"])
        self.assertIn("startup", [r["event"] for r in records])
        self.assertEqual(records[-1]["event"], "shutdown")

    def test_readiness_rechecks_dependency_recovery_and_storage_failure(self):
        with patch("app.main.system_status", return_value=READY):
            with TestClient(create_app(self.settings)) as client:
                self.assertEqual(client.get("/ready").status_code, 200)
                broken = {**READY, "status": "attention_required", "data": {"writable": False}}
                with patch("app.main.system_status", return_value=broken):
                    response = client.get("/ready")
                    self.assertEqual(response.status_code, 503)
                    self.assertFalse(response.json()["checks"]["data"])
                self.assertEqual(client.get("/ready").status_code, 200)

    def test_unexpected_audio_failures_persist_failure_and_release_lock(self):
        self.start_logging()
        with TestClient(create_app(self.settings)) as client:
            session = self.upload(client)
            lecture_id = session["lecture_id"]
            original = self.settings.data_root / "lectures" / lecture_id / "original/audio/private-lecture.wav"
            for route, function, key in (("normalize", "normalize_audio", "audio_processing"),
                                        ("plan-segments", "analyze_segmentation", "audio_segmentation"),
                                        ("export-parts", "export_audio_parts", "audio_exports")):
                with self.subTest(route=route), patch(f"app.main.{function}", side_effect=RuntimeError("secret C:/private/token")):
                    response = client.post(f"/api/lectures/{lecture_id}/{route}")
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("secret", response.text)
                self.assertEqual(read_session(self.settings, lecture_id)[key]["status"], "failed")
                self.assertFalse(client.app.state.processing_lock.locked())
                self.assertEqual(client.get("/health").status_code, 200)
                self.assertEqual(original.read_bytes(), AUDIO)
            with patch("app.main.normalize_audio", return_value={"status": "not_needed", "success": True, "error": None}):
                self.assertEqual(client.post(f"/api/lectures/{lecture_id}/normalize").status_code, 200)
        content = (self.settings.log_dir / "recora.log").read_text()
        for private in ("private-lecture.wav", "secret", "C:/private", str(self.root), FIELDS["course_name"]):
            self.assertNotIn(private, content)
        events = [json.loads(line)["event"] for line in content.splitlines()]
        for required in ("startup", "shutdown", "lecture_upload_accepted", "processing_start",
                         "processing_completion", "processing_failure"):
            self.assertIn(required, events)

    def test_unexpected_probe_failure_keeps_accepted_original_and_failed_session(self):
        with TestClient(create_app(self.settings)) as client:
            with patch("app.uploads.probe_audio", side_effect=RuntimeError("private path")):
                response = client.post("/api/lectures", data=FIELDS,
                                       files={"audio": ("lecture.wav", AUDIO, "audio/wav")})
            self.assertEqual(response.status_code, 503)
            job = next((self.settings.data_root / "lectures").iterdir())
            self.assertEqual((job / "original/audio/lecture.wav").read_bytes(), AUDIO)
            self.assertEqual(read_session(self.settings, job.name)["audio_probe"]["status"], "failed")
            self.assertEqual(client.get("/health").status_code, 200)

    def test_archive_generation_is_logged_through_results_action(self):
        harness = test_archives.ArchiveTests()
        harness.setUp()
        self.addCleanup(harness.doCleanups)
        session, _root = harness.lecture()
        self.start_logging()
        with TestClient(create_app(harness.settings)) as client:
            response = client.post(f'/api/lectures/{session["lecture_id"]}/prepare-results')
            self.assertEqual(response.status_code, 200, response.text)
        records = [json.loads(line) for line in (self.settings.log_dir / "recora.log").read_text().splitlines()]
        generated = [r for r in records if r["event"] == "archive_generation"]
        self.assertEqual(len(generated), 1)
        self.assertEqual(generated[0]["archive_count"], 2)

    def test_logs_rotate_and_total_retention_is_bounded(self):
        settings = Settings(log_dir=self.root / "logs", log_max_bytes=1024, log_backup_count=2)
        self.start_logging(settings)
        for _ in range(100):
            event("processing_completion", operation="normalize", lecture_id="a" * 32)
        files = list(settings.log_dir.iterdir())
        self.assertEqual(len(files), 3)
        self.assertLessEqual(sum(path.stat().st_size for path in files), 3 * 1024)
        for path in files:
            for line in path.read_text().splitlines():
                self.assertEqual(json.loads(line)["event"], "processing_completion")

    def test_server_tracebacks_and_request_details_are_not_formatted(self):
        try:
            raise RuntimeError("secret token C:/private/upload.wav")
        except RuntimeError:
            record = logging.LogRecord("uvicorn.error", logging.ERROR, "C:/private/source.py", 12,
                "Exception for /?token=secret", (), __import__("sys").exc_info())
        formatted = EventFormatter().format(record)
        self.assertNotIn("private", formatted)
        self.assertNotIn("secret", formatted)
        self.assertEqual(json.loads(formatted)["error_type"], "RuntimeError")

    def test_log_directory_failure_is_reported_safely(self):
        self.start_logging()
        blocked = self.root / "blocked"
        blocked.write_text("existing content")
        with patch("sys.stderr", new_callable=io.StringIO) as console:
            with self.assertRaisesRegex(ValueError, "rotating logs"):
                configure_logging(Settings(log_dir=blocked))
        self.assertIn("critical_dependency_failure", console.getvalue())
        self.assertNotIn(str(self.root), console.getvalue())
        self.assertEqual(blocked.read_text(), "existing content")

    def test_normal_runner_uses_configured_binding_one_worker_and_no_reload(self):
        settings = Settings(host="127.0.0.1", port=8123)
        with patch("app.runtime.load_settings", return_value=settings), \
             patch("app.runtime.configure_logging", return_value=[]), \
             patch("app.runtime.uvicorn.run") as run:
            self.assertEqual(main(), 0)
        self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1")
        self.assertEqual(run.call_args.kwargs["port"], 8123)
        self.assertEqual(run.call_args.kwargs["workers"], 1)
        self.assertFalse(run.call_args.kwargs["reload"])
        self.assertFalse(run.call_args.kwargs["access_log"])


if __name__ == "__main__":
    unittest.main()
