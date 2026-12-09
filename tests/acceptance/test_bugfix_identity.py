"""Backend model and receipt parsing are bounded data validation, not identity attestation."""

import hashlib
import json
import unittest

from crewshal.bugfix_identity import codex_backend_model, codex_receipt_model


def receipt_line(fields):
    return (json.dumps({"target": "codex_core::response_identity", "level": "INFO",
                        "fields": fields}) + "\n").encode()


def response(models, thread="fresh-thread"):
    return json.loads(json.dumps({
        "summary": {},
        "threadUsage": {
            "threadId": thread, "estimatedUsageCreditsMicros": 0,
            "groups": [{"estimatedUsageCreditsMicros": 0, "model": model} for model in models],
        },
    }))


class BugfixIdentityTests(unittest.TestCase):
    def test_receipt_identity_requires_every_distinct_owned_response(self):
        fields = {"thread_id": "thread", "turn_id": "turn", "response_id": "response-1",
                  "status": "observed", "model": "gpt-6.1-sol"}

        first = receipt_line(fields)
        second = receipt_line({**fields, "response_id": "response-2"})
        complete = first + second

        def read(raw, expected=None):
            return codex_receipt_model(raw, expected or hashlib.sha256(raw).hexdigest(),
                                       "thread", "turn")

        self.assertEqual(read(complete), "gpt-6.1-sol")
        for invalid in (
            first + receipt_line({**fields, "response_id": "response-2", "status": "missing", "model": ""}),
            first + first,
            first + receipt_line({**fields, "response_id": "response-2", "turn_id": "foreign"}),
            first + receipt_line({**fields, "response_id": "response-2", "model": "other-model"}),
            complete[:-1],
            complete.replace(b'"level": "INFO"', b'"level": "INFO", "level": "INFO"', 1),
        ):
            with self.subTest(invalid=invalid):
                self.assertIsNone(read(invalid))
        self.assertIsNone(read(complete, "0" * 64))

    def test_completion_models_bind_by_id_and_agree_with_headers(self):
        missing = {"thread_id": "thread", "turn_id": "turn", "response_id": "a",
                   "status": "missing", "model": ""}
        body = {"probe": "completed_body_model", "response_id": "a",
                "body_model_status": "present", "body_model": "gpt-6.1-sol"}
        core_a = receipt_line(missing)
        core_b = receipt_line({**missing, "response_id": "b"})
        body_a = receipt_line(body)
        body_b = receipt_line({**body, "response_id": "b"})
        warning = b"WARNING: proceeding, even though we could not create PATH aliases: permission denied\n"
        complete = body_a + core_a + body_b + core_b

        def read(raw):
            return codex_receipt_model(raw, hashlib.sha256(raw).hexdigest(), "thread", "turn")

        self.assertEqual(read(warning + complete), "gpt-6.1-sol")
        for invalid in (
            body_a + core_a + core_b,
            body_a + body_b + core_a,
            body_a + complete,
            body_a + core_a + receipt_line({**body, "response_id": "foreign"}) + core_b,
            body_a + receipt_line({**missing, "status": "observed", "model": "other"}),
            body_a + receipt_line({**missing, "status": "invalid"}),
            complete + warning,
        ):
            with self.subTest(invalid=invalid):
                self.assertIsNone(read(invalid))

    def test_one_backend_model_and_repeated_matching_groups(self):
        self.assertEqual(codex_backend_model("fresh-thread", response(["backend-model"])), "backend-model")
        self.assertEqual(codex_backend_model("fresh-thread", response(["backend-model"] * 64)), "backend-model")
        self.assertEqual(codex_backend_model("t" * 256, response(["m" * 256], "t" * 256)), "m" * 256)

    def test_config_selection_never_supplies_missing_execution_metadata(self):
        for value in (
            {"model": "selected-model", "modelProvider": "openai", "thread": {"id": "fresh-thread"}},
            {"model": "selected-model", "summary": {}, "threadUsage": None},
            {"model": "selected-model", "summary": {}, "threadUsage": {"threadId": "fresh-thread", "groups": []}},
            {"result": response(["backend-model"])},
        ):
            with self.subTest(value=value):
                self.assertIsNone(codex_backend_model("fresh-thread", value))

    def test_missing_stale_ambiguous_and_malformed_metadata_returns_unknown(self):
        values = [None, [], "payload", True, {}, {"threadUsage": None}, {"threadUsage": []},
                  response([]), response([None]), response(["first", "second"]),
                  response(["known", None]), response(["model"] * 65), response(["model"], "stale-thread")]
        for model in ("", " leading", "trailing ", "new\nline", "tab\tmodel", "nul\0model", "del\x7fmodel", "m" * 257, 7, True, {}, []):
            values.append(response([model]))
        for groups in (None, {}, "groups", [None], ["model"], [True], [{}, {"model": "model"}]):
            values.append({"threadUsage": {"threadId": "fresh-thread", "groups": groups}})
        for value in values:
            with self.subTest(value=value):
                self.assertIsNone(codex_backend_model("fresh-thread", value))

    def test_expected_thread_must_be_canonical_and_exact(self):
        for expected in (None, True, 7, "", " fresh-thread", "fresh-thread ", "fresh\nthread", "t" * 257):
            with self.subTest(expected=expected):
                self.assertIsNone(codex_backend_model(expected, response(["model"])))
        for actual in (None, True, 7, "FRESH-THREAD", " fresh-thread", "fresh-thread "):
            with self.subTest(actual=actual):
                self.assertIsNone(codex_backend_model("fresh-thread", response(["model"], actual)))
