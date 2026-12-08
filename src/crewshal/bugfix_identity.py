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
