"""Portfolio demo must use the packaged sample, not ask for user data."""

import asyncio
import unittest
from unittest.mock import patch

from backend import demo, main
from test_backend import asgi_request


class PortfolioSampleTests(unittest.TestCase):
    def tearDown(self):
        demo.predict_sample.cache_clear()

    def test_real_sample_inference_does_not_enable_or_record_diagnosis(self):
        initial_readiness = asyncio.run(asgi_request("GET", "/health"))[1]["diagnosis_ready"]
        with patch.object(main, "save_report") as save_report, patch.object(main, "create_alert") as create_alert:
            status, body = asyncio.run(asgi_request("GET", "/demo/sample"))
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "sample_result")
        self.assertEqual(body["expected_label"], "Tomato: healthy")
        self.assertEqual(body["predicted_label"], "Tomato: healthy")
        self.assertNotIn("confidence", body)
        self.assertEqual(asyncio.run(asgi_request("GET", "/health"))[1]["diagnosis_ready"], initial_readiness)
        save_report.assert_not_called()
        create_alert.assert_not_called()

    def test_missing_asset_is_a_controlled_error(self):
        with patch.object(demo, "SAMPLE", demo.SAMPLE.with_name("missing.jpg")):
            self.assertEqual(asyncio.run(asgi_request("GET", "/demo/sample"))[0], 503)
            self.assertEqual(asyncio.run(asgi_request("GET", "/demo/image"))[0], 503)

    def test_sample_image_is_the_packaged_jpeg(self):
        response = demo.sample_image()
        self.assertEqual(response.path, demo.SAMPLE)
        self.assertEqual(response.media_type, "image/jpeg")
        self.assertEqual(demo.SAMPLE.read_bytes()[:2], b"\xff\xd8")
