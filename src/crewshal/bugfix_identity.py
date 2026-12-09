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
_BODY_RECEIPT_FIELDS = {"probe", "response_id", "body_model_status", "body_model"}
_PATH_WARNING = "WARNING: proceeding, even though we could not create PATH aliases: "


def codex_receipt_model(
    raw: bytes, expected_digest: str, thread_id: str, turn_id: str,
) -> str | None:
    """Reconcile the reported model for each owned completion by response ID."""
    if (not raw or len(raw) > STREAM_BYTES or not raw.endswith(b"\n") or digest(raw) != expected_digest
            or not _receipt_identifier(thread_id) or not _receipt_identifier(turn_id)):
        return None
    header_models: dict[str, str | None] = {}
    body_models: dict[str, str | None] = {}
    try:
        lines = raw.decode("utf-8").split("\n")[:-1]
        if lines[0].startswith(_PATH_WARNING):
            lines = lines[1:]
        for line in lines:
            row = json.loads(line, object_pairs_hook=_pairs, parse_constant=_constant)
            if (not isinstance(row, dict) or row.get("target") != "codex_core::response_identity"
                    or row.get("level") != "INFO"):
                return None
            fields = row.get("fields")
            if not isinstance(fields, dict) or not _receipt_identifier(fields.get("response_id")):
                return None
            response_id = fields["response_id"]
            if set(fields) == _BODY_RECEIPT_FIELDS and fields["probe"] == "completed_body_model":
                if response_id in body_models:
                    return None
                body_models[response_id] = _reported_model(
                    fields["body_model_status"], fields["body_model"], "present", "absent",
                )
            elif (set(fields) == _RECEIPT_FIELDS
                    and fields["thread_id"] == thread_id and fields["turn_id"] == turn_id):
                if response_id in header_models:
                    return None
                header_models[response_id] = _reported_model(fields["status"], fields["model"], "observed", "missing")
            else:
                return None
    except (ValueError, RecursionError):
        return None

    if not header_models or (body_models and body_models.keys() != header_models.keys()):
        return None
    models: set[str] = set()
    for response_id, header_model in header_models.items():
        body_model = body_models.get(response_id)
        if header_model is not None and body_model is not None and header_model != body_model:
            return None
        model = header_model or body_model
        if model is None:
            return None
        models.add(model)
    return models.pop() if len(models) == 1 else None


def _reported_model(status: object, model: object, present: str, absent: str) -> str | None:
    if status == present and isinstance(model, str) and _receipt_identifier(model):
        return model
    if status == absent and model == "":
        return None
    raise ValueError("invalid native response model evidence")


def _receipt_identifier(value: object) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 256 and all("!" <= ch <= "~" for ch in value)
