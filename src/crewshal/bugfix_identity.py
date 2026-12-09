import json

from crewshal.app_server import _constant, _pairs
from crewshal.model import digest
from crewshal.runtime import STREAM_BYTES


def codex_backend_model(expected_thread_id: str, response: object) -> str | None:
    """Return the unique backend model from a decoded successful GetAccountTokenUsageResponse payload, or None.

    The collector must independently verify the successful native response, executable/route/auth/thread/source provenance.
    This function cannot attest origin or provider and grants no independence, permission, platform qualification, billing, or spending authority.
    Unknown or absent backend model must remain None. This packet calls no native endpoint.
    """
    if not isinstance(expected_thread_id, str) or not _canonical(expected_thread_id):
        return None
    if type(response) is not dict:
        return None
    usage = response.get("threadUsage")
    if type(usage) is not dict:
        return None
    thread_id = usage.get("threadId")
    if not isinstance(thread_id, str) or thread_id != expected_thread_id:
        return None
    groups = usage.get("groups")
    if type(groups) is not list or len(groups) < 1 or len(groups) > 64:
        return None
    model = None
    for group in groups:
        if type(group) is not dict:
            return None
        candidate = group.get("model")
        if not isinstance(candidate, str) or not _canonical(candidate):
            return None
        if model is None:
            model = candidate
        elif candidate != model:
            return None
    return model


def _canonical(value: str, limit: int = 256) -> bool:
    if len(value) < 1 or len(value) > limit:
        return False
    if value != value.strip():
        return False
    for ch in value:
        code = ord(ch)
        if code < 32 or code == 127:
            return False
    return True


_RECEIPT_FIELDS = {"thread_id", "turn_id", "response_id", "status", "model"}


def codex_receipt_model(
    raw: bytes, expected_digest: str, thread_id: str, turn_id: str,
) -> str | None:
    """Return the model only when every bound response receipt reports it."""
    if (not raw or len(raw) > STREAM_BYTES or not raw.endswith(b"\n") or digest(raw) != expected_digest
            or not _receipt_identifier(thread_id) or not _receipt_identifier(turn_id)):
        return None
    response_ids: set[str] = set()
    observed_model: str | None = None
    try:
        for line in raw.decode("utf-8").split("\n")[:-1]:
            row = json.loads(line, object_pairs_hook=_pairs, parse_constant=_constant)
            if (not isinstance(row, dict) or row.get("target") != "codex_core::response_identity"
                    or row.get("level") != "INFO"):
                return None
            fields = row.get("fields")
            if (not isinstance(fields, dict) or set(fields) != _RECEIPT_FIELDS
                    or fields["thread_id"] != thread_id or fields["turn_id"] != turn_id
                    or fields["status"] != "observed"):
                return None
            response_id, model = fields["response_id"], fields["model"]
            if (not _receipt_identifier(response_id) or response_id in response_ids
                    or not _receipt_identifier(model)
                    or (observed_model is not None and observed_model != model)):
                return None
            response_ids.add(response_id)
            observed_model = model
    except (ValueError, RecursionError):
        return None
    return observed_model


def _receipt_identifier(value: object) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 256 and all("!" <= ch <= "~" for ch in value)
