import io
import unittest

from PIL import Image, ImageDraw

from core.analyzer import determine_diagnosis
from detectors.ai_forensics import analyze_ai_forensics
from detectors.ela import analyze_ela
from detectors.metadata import analyze_metadata
from detectors.noise_variance import analyze_noise_variance
from models.analysis import AnalysisResult, DetectorResult
from tools.evaluate import metrics


def result(name, score=5, status="Pass", details="check complete"):
    return DetectorResult(detector=name, score=score, result=status, details=details)


class DiagnosisTests(unittest.TestCase):
    def test_sharp_text_and_compression_alone_do_not_trigger_document_alteration(self):
        image = Image.new("RGB", (240, 320), "white")
        ImageDraw.Draw(image).text((30, 70), "Sample total", fill="black", stroke_width=1)
        data = io.BytesIO()
        image.save(data, format="PNG")
        general = analyze_ai_forensics(data.getvalue())
        self.assertNotIn("[Document]", general.details)
        receipt = analyze_ai_forensics(data.getvalue(), check_document=True)
        self.assertNotIn("Possible document alteration", receipt.details)
        document_context = receipt.model_copy(update={"details": "[Document] Receipt check completed"})
        checks = [result("Metadata"), result("ELA", 65), result("Noise Variance"), document_context]
        self.assertNotEqual(determine_diagnosis(checks)[3], "document_tampered")

    def test_missing_exif_is_not_evidence_of_editing(self):
        image = Image.new("RGB", (32, 32), "white")
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG")
        metadata = analyze_metadata(buffer.getvalue())
        self.assertEqual(metadata.score, 0)

    def test_no_strong_signals_do_not_claim_authenticity(self):
        checks = [result(name) for name in ("Metadata", "ELA", "Noise Variance", "AI Forensics")]
        score, verdict, is_ai, category, confidence, summary = determine_diagnosis(checks)
        self.assertEqual((verdict, category, confidence), ("No Strong Signs Found", "inconclusive", None))
        self.assertIn("does not verify", summary)

    def test_failed_check_makes_report_inconclusive(self):
        checks = [result(name) for name in ("Metadata", "ELA", "Noise Variance")]
        checks.append(result("AI Forensics", 0, "Warning", "AI forensics check unavailable"))
        self.assertEqual(determine_diagnosis(checks)[1:4], ("Inconclusive", False, "inconclusive"))

    def test_ai_signal_is_not_presented_as_proof(self):
        checks = [result(name) for name in ("Metadata", "ELA", "Noise Variance")]
        checks.append(result("AI Forensics", 90, "Fail", "Possible AI generation signals"))
        diagnosis = determine_diagnosis(checks)
        self.assertEqual(diagnosis[1], "Possible AI Signals")
        self.assertFalse(diagnosis[2])
        self.assertIsNone(diagnosis[4])

    def test_evaluator_counts_abstentions_and_false_alarms(self):
        report = metrics([
            {"label": "authentic", "predicted": "inconclusive", "source": "camera"},
            {"label": "authentic", "predicted": "manipulated_image", "source": "camera"},
        ])["overall"]
        self.assertEqual(report["false_positive_rate_on_authentic"], 0.5)
        self.assertEqual(report["inconclusive"], 1)

    def test_failed_detectors_do_not_add_suspicion_or_fake_maps(self):
        self.assertEqual(analyze_ela(b"invalid")[0].score, 0)
        self.assertEqual(analyze_noise_variance(b"invalid")[0].score, 0)
        self.assertIn("unavailable", analyze_ai_forensics(b"invalid").details)

    def test_inconclusive_response_can_omit_debug_maps(self):
        response = AnalysisResult(results=[], finalScore=50, verdict="Inconclusive", category="inconclusive")
        self.assertIsNone(response.model_dump()["debugImages"])


if __name__ == "__main__":
    unittest.main()
