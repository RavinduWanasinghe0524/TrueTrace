import sys
import types
import unittest
import io
import json
from unittest.mock import patch

from PIL import Image
from core.provenance import check_provenance


class Reader:
    value = '{}'

    def __init__(self, mime_type, stream):
        assert mime_type == 'image/jpeg'
        assert stream.read() == b'jpeg'

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def json(self):
        return self.value


class ProvenanceTests(unittest.TestCase):
    def test_unsigned_jpeg_is_missing_with_real_sdk(self):
        output = io.BytesIO()
        Image.new('RGB', (16, 16), 'white').save(output, format='JPEG')
        self.assertEqual(check_provenance(output.getvalue(), 'image/jpeg').status, 'missing')

    def test_missing_invalid_and_verified_stay_separate(self):
        with patch.dict(sys.modules, {'c2pa': types.SimpleNamespace(Reader=Reader)}):
            for payload, expected in [
                ('{}', 'missing'),
                ('{"active_manifest":"id","validation_status":[{"code":"bad"}]}', 'invalid'),
                ('{"active_manifest":"id","validation_status":[{"code":"signingCredential.untrusted"}]}', 'untrusted'),
                ('{"active_manifest":"id","validation_status":[]}', 'verified'),
            ]:
                Reader.value = payload
                self.assertEqual(check_provenance(b'jpeg', 'image/jpeg').status, expected)

    def test_reader_error_is_unavailable(self):
        class BrokenReader:
            def __init__(self, *_):
                raise RuntimeError('verification engine failed')

        with patch.dict(sys.modules, {'c2pa': types.SimpleNamespace(Reader=BrokenReader)}):
            self.assertEqual(check_provenance(b'jpeg', 'image/jpeg').status, 'unavailable')

    def test_ai_creation_declaration_depends_on_active_credential(self):
        action = {
            "action": "c2pa.created",
            "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia",
        }
        manifest = {"assertions": [{"label": "c2pa.actions.v2", "data": {"actions": [action]}}]}
        store = {"active_manifest": "id", "manifests": {"id": manifest}}
        with patch.dict(sys.modules, {'c2pa': types.SimpleNamespace(Reader=Reader)}):
            for codes, expected in [
                ([], ("verified", True)),
                (["signingCredential.untrusted"], ("untrusted", True)),
                (["assertion.dataHash.mismatch"], ("invalid", False)),
            ]:
                store["validation_status"] = [{"code": code} for code in codes]
                Reader.value = json.dumps(store)
                result = check_provenance(b'jpeg', 'image/jpeg')
                self.assertEqual((result.status, result.declaresAiGeneration), expected)

            store["active_manifest"] = "different"
            store["manifests"]["different"] = {"assertions": []}
            store["validation_status"] = []
            Reader.value = json.dumps(store)
            self.assertFalse(check_provenance(b'jpeg', 'image/jpeg').declaresAiGeneration)
