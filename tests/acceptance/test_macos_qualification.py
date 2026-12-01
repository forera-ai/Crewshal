"""Native macOS qualification identity applicability checks.

Portable offline tests only. No Linux module is imported. Each case builds a
synthetic identity and synthetic results; no frozen artifact is read.
"""

import unittest

import pydantic

from crewshal.qualification import (
    MANDATORY_CASES,
    Qualification,
    QualificationIdentity,
    ProbeResult,
    assess_qualification,
)

DIGEST = "a" * 64
NATIVE = {
    "host_os": "macos",
    "host_kernel": "synthetic-xnu",
    "architecture": "arm64",
    "substrate": "macos-seatbelt",
}
FULL = dict(
    substrate_version="0.11.0",
    image=None,
    runtime="codex-rust-v0.167.0",
    toolchain="b" * 64,
    configuration="c" * 64,
    grant="d" * 64,
    harness="e" * 64,
    manifest="f" * 64,
    credential_design="0" * 64,
)


def _identity(**overrides):
    values: dict = dict(NATIVE)
    values.update(FULL)
    values.update(overrides)
    return QualificationIdentity(**values)


def _results(**overrides):
    cases = overrides.pop("cases", list(MANDATORY_CASES))
    statuses = overrides.pop("statuses", None)
    out = []
    for index, case in enumerate(cases):
        status = statuses[index] if statuses is not None else "passed"
        out.append(ProbeResult(case=case, status=status, observation="observed"))
    return out


def _record(identity=None, results=None):
    identity = identity if identity is not None else _identity()
    results = results if results is not None else _results()
    return Qualification(id="synthetic", identity=identity, results=results)


def _reasons(decision):
    return decision.reasons


class NativeTupleTests(unittest.TestCase):
    def test_native_without_image_is_qualified(self):
        decision = assess_qualification(_record(), _identity())
        self.assertEqual(decision.status, "qualified_for_later_authorization")
        self.assertEqual(_reasons(decision), [])
        self.assertFalse(decision.execution_allowed)

    def test_native_with_image_is_qualified(self):
        identity = _identity(image=DIGEST)
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "qualified_for_later_authorization")
        self.assertFalse(decision.execution_allowed)


class NearMissTests(unittest.TestCase):
    VARIANTS = [
        ("host_os wrong value", {"host_os": "darwin"}),
        ("host_os case variant", {"host_os": "MacOS"}),
        ("host_os trailing space", {"host_os": "macos "}),
        ("architecture wrong value", {"architecture": "aarch64"}),
        ("architecture case variant", {"architecture": "ARM64"}),
        ("substrate wrong value", {"substrate": "seatbelt"}),
        ("substrate case variant", {"substrate": "macos-Seatbelt"}),
        ("substrate wrong separator", {"substrate": "macos_seatbelt"}),
    ]

    def test_each_near_miss_requires_image(self):
        for label, overrides in self.VARIANTS:
            with self.subTest(label=label):
                identity = _identity(**overrides, image=None)
                decision = assess_qualification(_record(identity), identity)
                self.assertEqual(decision.status, "denied")
                self.assertIn("unresolved substrate/runtime/credential design", _reasons(decision))

    def test_near_misses_qualified_when_image_present(self):
        for label, overrides in self.VARIANTS:
            with self.subTest(label=label):
                identity = _identity(**overrides, image=DIGEST)
                decision = assess_qualification(_record(identity), identity)
                self.assertEqual(decision.status, "qualified_for_later_authorization")


class OtherPlatformTests(unittest.TestCase):
    def test_linux_with_image_qualified(self):
        identity = _identity(host_os="linux", substrate="bubblewrap", image=DIGEST)
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "qualified_for_later_authorization")

    def test_linux_without_image_denied(self):
        identity = _identity(host_os="linux", substrate="bubblewrap", image=None)
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "denied")

    def test_unknown_with_image_qualified(self):
        identity = _identity(host_os="unknown", substrate="unknown", image=DIGEST)
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "qualified_for_later_authorization")

    def test_unknown_without_image_denied(self):
        identity = _identity(host_os="unknown", substrate="unknown", image=None)
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "denied")


class UnresolvedFieldTests(unittest.TestCase):
    FIELDS = ["substrate_version", "runtime", "credential_design"]

    def test_each_nullable_field_denied(self):
        for field in self.FIELDS:
            with self.subTest(field=field):
                identity = _identity(**{field: None})
                decision = assess_qualification(_record(identity), identity)
                self.assertEqual(decision.status, "denied")
                self.assertIn("unresolved substrate/runtime/credential design", _reasons(decision))

    def test_image_nullable_only_for_exact_native_tuple(self):
        identity = _identity(substrate="macos-seatbelt ")
        decision = assess_qualification(_record(identity), identity)
        self.assertEqual(decision.status, "denied")


class MissingRecordTests(unittest.TestCase):
    def test_missing_record_denied_and_execution_forbidden(self):
        decision = assess_qualification(None, _identity())
        self.assertEqual(decision.status, "denied")
        self.assertIn("missing qualification", _reasons(decision))
        self.assertFalse(decision.execution_allowed)


class StaleIdentityTests(unittest.TestCase):
    FIELDS = [
        "host_os", "host_kernel", "architecture", "substrate", "substrate_version",
        "runtime", "toolchain", "configuration", "grant", "harness", "manifest",
        "credential_design",
    ]

    def test_stale_field_changes_denied(self):
        DIGEST_FIELDS = {"toolchain", "configuration", "grant", "harness", "manifest", "credential_design"}
        for field in self.FIELDS:
            with self.subTest(field=field):
                value = "1" * 64 if field in DIGEST_FIELDS else "x" * 10
                record_identity = _identity(**{field: value})
                decision = assess_qualification(_record(record_identity), _identity())
                self.assertEqual(decision.status, "denied")
                self.assertIn("stale qualification identity", _reasons(decision))

    def test_image_none_to_digest_is_stale(self):
        current = _identity(image=None)
        record_identity = _identity(image=DIGEST)
        decision = assess_qualification(_record(record_identity), current)
        self.assertIn("stale qualification identity", _reasons(decision))

    def test_digest_to_none_is_stale(self):
        current = _identity(image=DIGEST)
        record_identity = _identity(image=None)
        decision = assess_qualification(_record(record_identity), current)
        self.assertIn("stale qualification identity", _reasons(decision))


class MandatoryCaseTests(unittest.TestCase):
    def test_each_missing_case_denied(self):
        for case in MANDATORY_CASES:
            with self.subTest(case=case):
                cases = [c for c in MANDATORY_CASES if c != case]
                record = _record(results=_results(cases=cases))
                decision = assess_qualification(record, _identity())
                self.assertEqual(decision.status, "denied")
                self.assertIn("mandatory case set mismatch", _reasons(decision))

    def test_each_failed_case_denied(self):
        for case in MANDATORY_CASES:
            with self.subTest(case=case):
                statuses = ["failed" if c == case else "passed" for c in MANDATORY_CASES]
                record = _record(results=_results(statuses=statuses))
                decision = assess_qualification(record, _identity())
                self.assertEqual(decision.status, "denied")
                self.assertIn(f"{case}: failed", _reasons(decision))

    def test_each_unavailable_case_denied(self):
        for case in MANDATORY_CASES:
            with self.subTest(case=case):
                statuses = ["unavailable" if c == case else "passed" for c in MANDATORY_CASES]
                record = _record(results=_results(statuses=statuses))
                decision = assess_qualification(record, _identity())
                self.assertEqual(decision.status, "denied")
                self.assertIn(f"{case}: unavailable", _reasons(decision))

    def test_duplicate_case_denied(self):
        cases = list(MANDATORY_CASES) + [MANDATORY_CASES[0]]
        record = _record(results=_results(cases=cases))
        decision = assess_qualification(record, _identity())
        self.assertEqual(decision.status, "denied")
        self.assertIn("duplicate probe results", _reasons(decision))

    def test_extra_case_denied(self):
        cases = list(MANDATORY_CASES) + ["extra-case"]
        record = _record(results=_results(cases=cases))
        decision = assess_qualification(record, _identity())
        self.assertEqual(decision.status, "denied")
        self.assertIn("mandatory case set mismatch", _reasons(decision))


class ForgedBindingTests(unittest.TestCase):
    def test_forged_status_rejected_on_revalidation(self):
        forged = Qualification.model_construct(
            id="synthetic",
            identity=_identity(),
            results=[
                ProbeResult.model_construct(case=case, status="forged", observation="x")
                for case in MANDATORY_CASES
            ],
        )
        with self.assertRaises(pydantic.ValidationError):
            assess_qualification(forged, _identity())

    def test_forged_digest_rejected_on_revalidation(self):
        forged_identity = QualificationIdentity.model_construct(
            **{**NATIVE, **FULL, "toolchain": "not-a-digest"}
        )
        forged = Qualification.model_construct(
            id="synthetic", identity=forged_identity, results=_results()
        )
        with self.assertRaises(pydantic.ValidationError):
            assess_qualification(forged, _identity())

    def test_forged_observation_rejected_on_revalidation(self):
        forged_result = ProbeResult.model_construct(case="case-x", status="passed", observation="")
        forged = Qualification.model_construct(
            id="synthetic", identity=_identity(), results=[forged_result] + _results()[1:]
        )
        with self.assertRaises(pydantic.ValidationError):
            assess_qualification(forged, _identity())

    def test_record_identity_mismatch_is_stale_not_forged_valid(self):
        record = _record(identity=_identity(runtime="other-runtime"))
        decision = assess_qualification(record, _identity())
        self.assertEqual(decision.status, "denied")


class ExecutionFlagTests(unittest.TestCase):
    def test_record_cannot_claim_execution_allowed(self):
        with self.assertRaises(pydantic.ValidationError):
            Qualification(
                id="synthetic",
                identity=_identity(),
                results=_results(),
                execution_allowed=True,
            )

    def test_decision_cannot_claim_execution_allowed(self):
        from crewshal.qualification import QualificationDecision

        with self.assertRaises(pydantic.ValidationError):
            QualificationDecision(
                status="qualified_for_later_authorization",
                reasons=[],
                execution_allowed=True,
            )

    def test_qualified_decision_keeps_execution_forbidden(self):
        decision = assess_qualification(_record(), _identity())
        self.assertIs(decision.execution_allowed, False)


class InputImmutabilityTests(unittest.TestCase):
    def test_record_and_identity_unchanged(self):
        identity = _identity()
        record = _record(identity=identity)
        record_dump = record.model_dump()
        identity_dump = identity.model_dump()
        assess_qualification(record, identity)
        self.assertEqual(record.model_dump(), record_dump)
        self.assertEqual(identity.model_dump(), identity_dump)
        self.assertEqual(record.identity, identity)


if __name__ == "__main__":
    unittest.main()
