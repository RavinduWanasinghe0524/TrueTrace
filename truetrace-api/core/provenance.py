"""Read embedded Content Credentials without treating their absence as image evidence."""
import io
import json
import logging

from models.analysis import ProvenanceResult

logger = logging.getLogger(__name__)


def check_provenance(image_bytes: bytes, mime_type: str) -> ProvenanceResult:
    try:
        from c2pa import Reader

        with Reader(mime_type, io.BytesIO(image_bytes)) as reader:
            store = json.loads(reader.json())
    except Exception as exc:
        message = str(exc).lower()
        if "no claim found" in message or "no manifest" in message or "manifestnotfound" in message or "no jumbf data found" in message:
            return ProvenanceResult(status="missing", message="No embedded Content Credentials found. This does not imply manipulation.")
        logger.warning("Content Credentials check failed: %s", exc)
        return ProvenanceResult(status="unavailable", message="Content Credentials could not be checked for this file.")

    if not store.get("active_manifest"):
        return ProvenanceResult(status="missing", message="No embedded Content Credentials found. This does not imply manipulation.")
    validation = store.get("validation_status") or []
    if validation and all(item.get("code") == "signingCredential.untrusted" for item in validation):
        return ProvenanceResult(status="untrusted", message="Embedded Content Credentials were found, but the signer is not trusted by this checker. This does not prove the file was altered.")
    if validation:
        return ProvenanceResult(status="invalid", message="Embedded Content Credentials did not pass validation. Check the original file and its history.")
    return ProvenanceResult(status="verified", message="Embedded Content Credentials passed the SDK's available validation checks. This does not establish that the pictured claim is true.")
