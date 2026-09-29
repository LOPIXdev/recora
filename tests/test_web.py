from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


class WebTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.client = self.enterContext(TestClient(create_app(Settings(data_root=self.root / "data"))))

    def test_home_and_linked_assets_are_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("PROCESS LECTURE", response.text)
        self.assertIn('id="plan-button"', response.text)
        self.assertIn('id="segmentation-preview"', response.text)
        self.assertIn("Nominal ranges before export overlap", response.text)
        self.assertIn('id="export-button"', response.text)
        self.assertIn('id="audio-part-list"', response.text)
        self.assertIn('id="image-metadata-table"', response.text)
        self.assertIn('id="image-metadata-rows"', response.text)
        self.assertIn('id="audio-start-form"', response.text)
        self.assertIn('id="audio-start-clock" type="time" step="1"', response.text)
        self.assertIn('id="audio-start-other-date"', response.text)
        self.assertIn('id="visual-clock-form"', response.text)
        self.assertIn('id="visual-clock-offset" type="number" step="1"', response.text)
        self.assertIn("Adjusted capture time", response.text)
        self.assertIn("raw photo time + correction", response.text)
        self.assertIn('id="visual-timeline-table"', response.text)
        self.assertIn('id="visual-timeline-rows"', response.text)
        self.assertIn("Global audio time", response.text)
        self.assertIn('id="visual-parts-table"', response.text)
        self.assertIn('id="visual-parts-rows"', response.text)
        self.assertIn("Primary Part", response.text)
        self.assertIn("Part-local", response.text)
        for path, mime in (("/static/styles.css", "text/css"), ("/static/app.js", "javascript")):
            asset = self.client.get(path)
            self.assertEqual(asset.status_code, 200)
            self.assertIn(mime, asset.headers["content-type"])

    def test_static_mount_does_not_expose_backend_or_upload_data(self):
        private = self.root / "data/lectures/private.txt"
        private.write_text("private media", encoding="utf-8")
        for path in ("/data/lectures/private.txt", "/static/%2e%2e/main.py",
                     "/static/%2e%2e/%2e%2e/data/lectures/private.txt", "/static/main.py"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 404)
            self.assertNotIn("private media", response.text)


if __name__ == "__main__":
    unittest.main()
