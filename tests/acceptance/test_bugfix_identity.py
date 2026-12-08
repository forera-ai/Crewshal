"""Backend model extraction is bounded data parsing, not identity attestation."""

import json
import unittest

from crewshal.bugfix_identity import codex_backend_model


def response(models, thread="fresh-thread"):
    return json.loads(json.dumps({
        "summary": {},
        "threadUsage": {
            "threadId": thread, "estimatedUsageCreditsMicros": 0,
            "groups": [{"estimatedUsageCreditsMicros": 0, "model": model} for model in models],
        },
    }))


class BugfixIdentityTests(unittest.TestCase):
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
