"""Project initialization and the explicitly admitted supervised native pilot."""

import argparse
import json
from pathlib import Path
import sys
import sqlite3
from typing import TextIO

from crewshal.discovery import Limits, discover
from crewshal.model import (
    DecisionBatch,
    HumanDecision,
    ProjectModel,
    decide,
    model_digest,
    reconcile,
)
from crewshal.state import MAX_RECORD_BYTES, ModelStore, default_state, export_model, load_model


def interact(model: ProjectModel, source: TextIO, output: TextIO) -> ProjectModel:
    result = model
    for proposal in model.facts:
        if proposal.decision != "pending":
            continue
        locations = ", ".join(f"{s.path} [{s.location}]" for s in proposal.sources) or "no source"
        print(f"{proposal.id}: {proposal.value!r} ({proposal.origin}; {locations})", file=output)
        print(
            "confirm / reject / correct <literal value> / skip: ", end="", file=output, flush=True
        )
        answer = source.readline()
        if not answer:
            raise ValueError("interaction ended before explicit decisions; state not saved")
        answer = answer.strip()
        if not answer or answer == "skip":
            continue
        if answer.startswith("correct "):
            decision = HumanDecision(
                fact_id=proposal.id,
                action="correct",
                value=answer[8:],
                reason="interactive human correction",
            )
            result = decide(result, [decision])
            print("confirm corrected value / skip: ", end="", file=output, flush=True)
            confirmation = source.readline()
            if not confirmation:
                raise ValueError("interaction ended before confirmation; state not saved")
            if confirmation.strip() == "confirm":
                result = decide(
                    result,
                    [
                        HumanDecision(
                            fact_id=proposal.id,
                            action="confirm",
                            reason="interactive human confirmation",
                        )
                    ],
                )
            elif confirmation.strip() not in {"", "skip"}:
                raise ValueError("expected confirm or skip")
        elif answer in {"confirm", "reject"}:
            result = decide(
                result,
                [
                    HumanDecision.model_validate(
                        {
                            "fact_id": proposal.id,
                            "action": answer,
                            "reason": "interactive human decision",
                        }
                    )
                ],
            )
        else:
            raise ValueError("expected confirm, reject, correct <value>, or skip")
    return result


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        prog="crewshal", description="Project discovery and supervised native pilot"
    )
    commands = result.add_subparsers(dest="command", required=True)
    initialize = commands.add_parser(
        "init", help="discover, optionally correct/confirm, save externally"
    )
    initialize.add_argument("repository", type=Path)
    initialize.add_argument("--state-dir", type=Path, default=default_state())
    initialize.add_argument(
        "--migrate-state",
        action="store_true",
        help="explicit supported state migration with backup",
    )
    choices = initialize.add_mutually_exclusive_group()
    choices.add_argument("--interactive", action="store_true", help="read explicit human decisions")
    choices.add_argument(
        "--decisions", type=Path, help="replay an explicit digest-bound decision batch"
    )
    initialize.add_argument(
        "--export", metavar="RELATIVE_FILE", help="explicit new repository export"
    )
    initialize.add_argument("--max-files", type=int, default=2000)
    initialize.add_argument("--max-file-bytes", type=int, default=262144)
    initialize.add_argument("--max-total-bytes", type=int, default=2097152)
    initialize.add_argument("--max-depth", type=int, default=12)
    show = commands.add_parser(
        "show", help="inspect stored model; does not refresh source validity"
    )
    show.add_argument("repository", type=Path)
    show.add_argument("--state-dir", type=Path, default=default_state())
    show.add_argument(
        "--migrate-state",
        action="store_true",
        help="explicit supported state migration with backup",
    )
    show.add_argument("--digest", action="store_true", help="digest for explicit decision replay")
    validate = commands.add_parser("validate", help="refuse malformed or unsupported model records")
    validate.add_argument("model", type=Path)
    run = commands.add_parser("run", help="run the explicitly acknowledged supervised README pilot")
    run.add_argument("--supervised-pilot", action="store_true", help="accept unqualified native controls")
    run.add_argument(
        "--accept-subscription-usage", action="store_true", help="accept unknown native subscription use"
    )
    run.add_argument("--output", type=Path, required=True, help="new private pilot output directory")
    review = commands.add_parser("review", help="review an explicit committed range in a limited native profile")
    review.add_argument("repository", type=Path)
    review.add_argument("--base", required=True, help="full base commit ID")
    review.add_argument("--head", required=True, help="full head commit ID")
    review.add_argument("--dirty-policy", choices=["exclude"], required=True)
    scope = review.add_mutually_exclusive_group(required=True)
    scope.add_argument("--scope", action="append", help="explicit permitted changed path; repeat for each path")
    scope.add_argument("--scope-changed", action="store_true", help="explicitly admit all paths in this committed range")
    review.add_argument("--output", type=Path, required=True, help="new private output directory outside repositories")
    decisions = review.add_mutually_exclusive_group()
    decisions.add_argument("--interactive", action="store_true", help="confirm facts from the exact historical head")
    decisions.add_argument("--decisions", type=Path, help="explicit digest-bound historical-model decisions")
    review.add_argument("--prepare-only", action="store_true", help="save source and model proposal without a model submission")
    review.add_argument("--supervised-review", action="store_true", help="accept the limited, unqualified native review profile")
    review.add_argument("--accept-subscription-usage", action="store_true", help="accept unknown native subscription use")
    recovery = commands.add_parser("review-recover", help="mark uncertain review launches interrupted without replay")
    recovery.add_argument("output", type=Path)
    bugfix = commands.add_parser("bugfix", help="prepare a bug-fix proposal without executing checks or runtimes")
    bugfix.add_argument("repository", type=Path)
    bugfix.add_argument("--revision", required=True)
    bugfix.add_argument("--include", action="append", required=True, dest="included_paths")
    bugfix.add_argument("--scope", required=True, action="append", dest="allowed_path",
                        help="include one writable file in the exact task scope (repeatable)")
    bugfix.add_argument("--requirement", required=True)
    bugfix.add_argument("--check-program", type=Path, required=True)
    bugfix.add_argument("--check-sha256", required=True)
    bugfix.add_argument("--interpreter", type=Path, required=True)
    bugfix.add_argument("--expected-exit-code", type=int, required=True)
    bugfix.add_argument("--expected-stdout", required=True, help="expected failing stdout SHA-256")
    bugfix.add_argument("--expected-stderr", required=True, help="expected failing stderr SHA-256")
    bugfix.add_argument("--dirty-policy", choices=["exclude"], required=True)
    bugfix.add_argument("--output", type=Path, required=True)
    bugfix.add_argument("--decisions", type=Path)
    bugfix.add_argument("--reuse-model", type=Path, help="reuse current project facts from a prior model")
    bugfix.add_argument("--prepare-only", action="store_true")
    plan = commands.add_parser("bugfix-plan", help="prepare exact staged profiles without submitting a task")
    plan.add_argument("prepared", type=Path)
    plan.add_argument("--output", type=Path, required=True)
    plan.add_argument("--codex", type=Path, required=True)
    plan.add_argument("--claude", type=Path, required=True)
    plan.add_argument("--implementation-model", required=True)
    plan.add_argument("--review-model", required=True)
    plan.add_argument("--native-home", type=Path, required=True)
    plan.add_argument("--codex-home", type=Path, required=True)
    plan.add_argument("--native-path", required=True)
    plan.add_argument("--validator-library", type=Path, action="append", required=True)
    plan.add_argument("--disable-mcp-server", action="append", default=[],
                      help="bind a Codex MCP server to disable at startup (repeatable)")
    plan.add_argument("--codex-response-receipts", action="store_true",
                      help="bind the isolated receipt-enabled Codex build and its Code Mode helper")
    plan.add_argument("--reverse-roles", action="store_true", help="bind Claude implementation and Codex review")
    stage = commands.add_parser("bugfix-stage", help="perform one separately approved stage; never replay")
    stage.add_argument("output", type=Path)
    stage.add_argument("action", choices=["approve-task", "admit-native", "baseline", "implement", "approve-candidate",
                                          "check", "review", "read-review", "inspect"])
    stage.add_argument("--decision", type=Path)
    stage.add_argument("--admission-id")
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    original_bytecode_setting = sys.dont_write_bytecode
    if args.command in {"bugfix", "bugfix-plan", "bugfix-stage"}:
        # The coordinator can share the validator's virtual environment. Lazy
        # imports must not add files to the validator's bound dependencies.
        sys.dont_write_bytecode = True
    try:
        if args.command == "bugfix-plan":
            from crewshal.bugfix_flow import prepare_stages
            result = prepare_stages(args.prepared, args.output, codex=args.codex, claude=args.claude,
                implementation_model=args.implementation_model, review_model=args.review_model,
                native_home=args.native_home, codex_home=args.codex_home, native_path=args.native_path,
                validator_libraries=args.validator_library,
                disabled_mcp_servers=tuple(args.disable_mcp_server),
                codex_response_receipts=args.codex_response_receipts, reverse_roles=args.reverse_roles)
            json.dump(result, sys.stdout, indent=2)
            sys.stdout.write("\n")
            return 0
        if args.command == "bugfix-stage":
            from crewshal.bugfix_flow import stage_step
            result = stage_step(args.output, args.action, args.decision, args.admission_id)
            json.dump(result, sys.stdout, indent=2)
            sys.stdout.write("\n")
            successful={"owner_decision_recorded","native_admission_recorded","expected_failure_captured",
                "candidate_check_passed","awaiting_candidate_approval","review_completed_limited","inspection_only"}
            return 0 if result.get("status") in successful else 1
        if args.command == "bugfix":
            from crewshal.bugfix_command import prepare_bugfix

            result = prepare_bugfix(
                args.repository, args.output, revision=args.revision, included_paths=args.included_paths,
                allowed_path=args.allowed_path, requirement=args.requirement,
                check_program=args.check_program, check_sha256=args.check_sha256,
                interpreter=args.interpreter, expected_exit_code=args.expected_exit_code,
                expected_stdout=args.expected_stdout, expected_stderr=args.expected_stderr,
                dirty_policy=args.dirty_policy, prepare_only=args.prepare_only, decisions=args.decisions,
                reuse_model=args.reuse_model,
            )
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        if args.command == "review":
            from crewshal.review_command import run_review

            result = run_review(
                args.repository, args.output, base=args.base, head=args.head,
                scope=args.scope, scope_changed=args.scope_changed,
                dirty_policy=args.dirty_policy, supervised_review=args.supervised_review,
                accept_subscription_usage=args.accept_subscription_usage,
                interactive=args.interactive, decisions=args.decisions, prepare_only=args.prepare_only,
            )
            print(json.dumps(result, indent=2, sort_keys=True))
            if result["status"] in {"prepared", "review_completed_limited"}:
                return 0
            return 130 if result["status"] == "cancelled" else 2
        if args.command == "review-recover":
            from crewshal.durable import CoordinatorStore

            output = args.output.resolve(strict=True)
            if not (output / "state" / "coordinator.sqlite3").is_file():
                raise ValueError("existing review coordinator state required")
            recovery_store = CoordinatorStore(output / "state")
            try:
                interrupted = recovery_store.reconcile_launches()
            finally:
                recovery_store.close()
            print(json.dumps({"status": "inspection_required", "interrupted": interrupted,
                              "replayed": False, "process_cleanup": "not performed"}, indent=2))
            return 0
        if args.command == "run":
            from crewshal.supervised import run_supervised_pilot

            result = run_supervised_pilot(
                args.output,
                supervised_pilot=args.supervised_pilot,
                accept_subscription_usage=args.accept_subscription_usage,
            )
            print(json.dumps(result, indent=2, sort_keys=True))
            if result["status"] == "supervised_pilot_passed":
                return 0
            if result["status"] == "supervised_pilot_interrupted":
                return 130
            return 2 if result["status"] == "refused" else 1
        if args.command == "validate":
            print(load_model(args.model).public_json(), end="")
            return 0
        root = args.repository.resolve(strict=True)
        store = ModelStore(root, args.state_dir, migrate=args.migrate_state)
        previous = store.load()
        if args.command == "show":
            if previous is None:
                raise ValueError("no stored model; run init first")
            print(
                model_digest(previous) if args.digest else previous.public_json(),
                end="\n" if args.digest else "",
            )
            return 0
        limits = Limits(
            files=args.max_files,
            file_bytes=args.max_file_bytes,
            total_bytes=args.max_total_bytes,
            depth=args.max_depth,
        )
        raw = discover(root, limits)
        fingerprint = model_digest(raw)
        model = reconcile(raw, previous)
        if args.interactive:
            model = interact(model, sys.stdin, sys.stderr)
        elif args.decisions:
            with args.decisions.open("rb") as stream:
                data = stream.read(MAX_RECORD_BYTES + 1)
            if len(data) > MAX_RECORD_BYTES:
                raise ValueError("decision batch exceeds size limit")
            batch = DecisionBatch.model_validate_json(data)
            if batch.model_digest != model_digest(model):
                raise ValueError("decision batch is stale or belongs to another model")
            model = decide(model, batch.decisions)
        if fingerprint != model_digest(discover(root, limits)):
            raise ValueError("discovery inputs changed during interaction; repeat init")
        if args.export:
            export_model(root, args.export, model)
        store.save(model)
        print(model.public_json(), end="")
        print(
            f"{len(model.unresolved)} unresolved facts; no execution authority granted",
            file=sys.stderr,
        )
        return 0
    except (OSError, ValueError, RecursionError, sqlite3.Error) as error:
        print(f"crewshal: {error}", file=sys.stderr)
        return 2
    finally:
        sys.dont_write_bytecode = original_bytecode_setting
