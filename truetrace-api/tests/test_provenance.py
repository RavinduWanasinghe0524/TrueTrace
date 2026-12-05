import sys
import types
import unittest
import io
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
