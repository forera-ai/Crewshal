"""Installed stages for one explicitly approved limited native bug-fix workflow.

Preparation launches nothing. Each execution stage requires current separate
owner records. Pending and failed launches never replay automatically.
"""

from __future__ import annotations

import json
from contextlib import closing
import os
from pathlib import Path
import re
import stat
import sys
import time
from typing import TYPE_CHECKING, Literal

from crewshal.bugfix_baseline import BugfixPolicy, BugfixPreparation, capture_bugfix_baseline
from crewshal.bugfix_native import (
    CODEX_RECEIPT_LOGS, CandidateStage, NativeAdmission, NativeCapture, NativeProfile, capture_native,
    codex_receipt_host, native_binary_digest, native_review_user, stage_candidate,
)
from crewshal.bugfix_validator import (
    CONTROL_PROGRAM, ValidatorCheckCapture, ValidatorControls, ValidatorProfile, authorize_validator,
    capture_validator_controls, capture_validator_process, profile_proposal,
)
from crewshal.candidate import prepare_candidate
from crewshal.contracts import Approval, Attempt, Binding, Digest, Record, Run, Task, record_digest
from crewshal.integration import scope_digest
from crewshal.model import ProjectModel, digest, model_digest

if TYPE_CHECKING:
    from crewshal.durable import CoordinatorStore

TOKEN = "r3-staged-coordinator"


def _virtualenv_hook_inputs(site: Path) -> list[Path]:
    """Bind actual startup inputs without requiring an absent optional hook."""
    from crewshal.bugfix_command import _read_regular

    pth=sorted(site.glob("*.pth"))
    referenced=False
    for path in pth:
        for line in _read_regular(path,65536).decode("utf-8").splitlines():
            if line.startswith(("import ","import\t")) and re.search(r"\b_virtualenv\b",line):
                referenced=True
    helper=site/"_virtualenv.py"
    if helper.exists() or helper.is_symlink():
        return [*pth,helper]
    if referenced:
        raise ValueError("virtualenv startup hook references a missing _virtualenv.py")
    return pth


class StagePlan(Record):
    project_id: Digest
    output_root: str
    binding: Binding
    baseline_profile: str
    candidate_profile: str
    implementation_profile: str
    review_profile: str
    baseline_root: str
    snapshot_root: str
    execution_allowed: Literal[False] = False


def prepare_stages(
    prepared: Path, output: Path, *, codex: Path, claude: Path, implementation_model: str,
    review_model: str, native_home: Path, codex_home: Path, native_path: str,
    validator_libraries: list[Path],
    disabled_mcp_servers: tuple[str, ...] = (),
    codex_response_receipts: bool = False,
    reverse_roles: bool = False,
) -> dict[str,object]:
    """Build current explicit profile proposals without launching any command."""
    from crewshal.durable import CoordinatorStore
    from crewshal.bugfix_command import _read_regular
    from crewshal.review_command import _output_path, installation_metadata, write_json
    from crewshal.review_snapshot import _canonical_root, _git_dir, _identity

    if sys.platform != "darwin":
        raise ValueError("this limited staged proposal requires the selected macOS host")
    codex = codex.resolve(strict=True)
    codex_home = codex_home.resolve(strict=True)
    receipt_host = native_binary_digest(codex_receipt_host(codex, codex_home)) if codex_response_receipts else None
    prepared=prepared.resolve(strict=True)
    project=ProjectModel.model_validate_json(_read_regular(prepared/"project.json",4194304))
    task=Task.model_validate_json(_read_regular(prepared/"task.json",4194304))
    policy=BugfixPolicy.model_validate_json(_read_regular(prepared/"policy.json",4194304))
    preparation=BugfixPreparation.model_validate_json(_read_regular(prepared/"preparation.json",4194304))
    if (preparation.binding.model!=model_digest(project) or preparation.binding.task!=record_digest(task)
            or preparation.policy!=record_digest(policy) or policy.native_profiles or policy.baseline_profile
            or policy.candidate_profile or len(task.checks)!=1 or task.checks[0]!=policy.definition):
        raise ValueError("only an unchanged passive preparation can create stage proposals")
    if reverse_roles and len(policy.allowed_paths) != 1:
        raise ValueError("the limited Claude edit requires exactly one scoped source file")
    if preparation.repository_root is None:
        raise ValueError("stage preparation requires the bound original repository root")
    deadline=time.monotonic()+120
    repository=_canonical_root(Path(preparation.repository_root),deadline)
    if (_identity(repository,_git_dir(repository,deadline))!=policy.repository
            or digest(os.fsencode(repository))!=project.project_id):
        raise ValueError("original repository identity changed before stage preparation")
    output=_output_path(repository,output)
    output=_output_path(prepared,output)
    output.mkdir(mode=0o700)
    scratch=output/"validator-scratch"
    impl_scratch=output/"implementation-scratch"
    review_scratch=output/"review-scratch"
    for path in (scratch,impl_scratch,review_scratch):
        path.mkdir(mode=0o700)
    probe=output/"validator-controls.py"
    probe.write_text(CONTROL_PROGRAM)
    initial=prepare_candidate(prepared/"baseline",output/"baseline-check",policy.included_paths)
    working=prepare_candidate(prepared/"baseline",output/"working",policy.included_paths)
    if initial!=preparation.initial or working!=initial:
        raise ValueError("stage copies differ from the original immutable preparation")
    environment={"HOME":str(scratch/"empty-home"),"TMPDIR":str(scratch),"PYTHONDONTWRITEBYTECODE":"1","LANG":"C"}
    definition=policy.definition.model_copy(update={"environment":digest(json.dumps(environment,sort_keys=True).encode())})
    invocation=Path(definition.argv[0])
    venv=invocation.parent.parent
    site=venv/"lib"/f"python{sys.version_info.major}.{sys.version_info.minor}"/"site-packages"
    packages=[site/name for name in ("pydantic","pydantic_core","annotated_types","typing_inspection")]
    files=[venv/"pyvenv.cfg",site/"typing_extensions.py",*_virtualenv_hook_inputs(site),*validator_libraries]
    if policy.interpreter_identity is None or not validator_libraries:
        raise ValueError("explicit interpreter identity and observed validator libraries are required")
    identity=policy.interpreter_identity
    assert identity is not None
    def validator(identifier: str,copy: Path) -> ValidatorProfile:
        return profile_proposal(identifier=identifier,copy_root=copy,definition=definition,
            interpreter_identity=identity,scratch=scratch,probe_program=probe,
            read_roots=[*packages,invocation.resolve(strict=True).parent.parent,
                Path("/System/Library"),Path("/usr/lib"),Path("/usr/share/zoneinfo")],
            extra_files=files,read_directories=[site])
    baseline=validator("baseline-validator",output/"baseline-check")
    candidate=validator("candidate-validator",output/"candidate")
    native_environment={"HOME":str(native_home.resolve(strict=True)), "PATH":native_path, "LANG":"C"}
    receipt_environment = CODEX_RECEIPT_LOGS if codex_response_receipts else {}
    codex_role: Literal["implementation", "review"] = "review" if reverse_roles else "implementation"
    claude_role: Literal["implementation", "review"] = "implementation" if reverse_roles else "review"
    codex_scratch = review_scratch if reverse_roles else impl_scratch
    claude_scratch = impl_scratch if reverse_roles else review_scratch
    codex_profile=NativeProfile(id=f"codex-{codex_role}",role=codex_role,executable=str(codex),
        binary=native_binary_digest(codex),version="codex-cli 0.167.0",
        runtime="codex" if reverse_roles else None,
        requested_model=review_model if reverse_roles else implementation_model,
        candidate_root=str(output/("candidate" if reverse_roles else "working")),scratch=str(codex_scratch),
        allowed_path=None if reverse_roles else policy.allowed_paths[0],
        additional_write_paths=() if reverse_roles else tuple(policy.allowed_paths[1:]),
        environment={"HOME": native_environment["HOME"], "CODEX_HOME": str(codex_home),
                     "PATH": native_path, "LANG": "C", **receipt_environment,
                     "TMPDIR": str(codex_scratch)},
        installation=installation_metadata(codex_home/"installation_id"),
        deadline_seconds=120,disabled_mcp_servers=disabled_mcp_servers,code_mode_host=receipt_host)
    claude_profile=NativeProfile(id=f"claude-{claude_role}",role=claude_role,executable=str(claude.resolve(strict=True)),
        binary=native_binary_digest(claude.resolve(strict=True)),version="2.1.322 (Claude Code)",
        runtime="claude" if reverse_roles else None,
        requested_model=implementation_model if reverse_roles else review_model,
        candidate_root=str(output/("working" if reverse_roles else "candidate")),scratch=str(claude_scratch),
        allowed_path=policy.allowed_paths[0] if reverse_roles else None,
        environment={**native_environment, "TMPDIR":str(claude_scratch),"USER":native_review_user()},
        deadline_seconds=120)
    implementation, review = (claude_profile, codex_profile) if reverse_roles else (codex_profile, claude_profile)
    task=task.model_copy(update={"checks":[definition]})
    policy=BugfixPolicy.model_validate({**policy.model_dump(),"definition":definition,"task":record_digest(task),
        "baseline_profile":record_digest(baseline),"candidate_profile":record_digest(candidate),
        "native_profiles":{"implementation":record_digest(implementation),"review":record_digest(review)}})
    current=Binding(model=model_digest(project),task=record_digest(task),policy=record_digest(policy),
                    scope=scope_digest(policy.allowed_paths),candidate=record_digest(initial))
    preparation=preparation.model_copy(update={"binding":current,"policy":record_digest(policy)})
    plan=StagePlan(id=policy.id,project_id=project.project_id,output_root=str(output),binding=current,baseline_profile=baseline.id,
        candidate_profile=candidate.id,implementation_profile=implementation.id,review_profile=review.id,
        baseline_root=str(output/"baseline-check"),snapshot_root=str(output/"candidate"))
    with closing(CoordinatorStore(output/"state")) as store:
        with store.transaction():
            for kind,item in (("project",project),("task",task),("bugfix_policy",policy),("bugfix_preparation",preparation),
                ("stage_plan",plan),("validator_profile",baseline),("validator_profile",candidate),
                ("native_profile",implementation),("native_profile",review)):
                store._put(kind,item.project_id if isinstance(item,ProjectModel) else item.id,item,0)
                store._artifact(record_digest(item),item.model_dump_json().encode())
    for name,item in (("plan",plan),("policy",policy),("task",task),("baseline-profile",baseline),
                      ("candidate-profile",candidate),("implementation-profile",implementation),("review-profile",review)):
        write_json(output/(name+".json"),item.model_dump())
    write_json(output/"task-approval.template.json",{"schema_version":1,"id":"task-owner","run_id":plan.id,
        "binding":current.model_dump(),"owner":"","reason":""})
    write_json(output/"implementation-admission.template.json",{"schema_version":1,"id":"implementation-admission",
        "run_id":plan.id,"binding":current.model_dump(),"profile":record_digest(implementation),
        "policy":digest(implementation.seatbelt().encode()),"owner":"","reason":"",
        "accept_subscription_usage":False,"accept_external_write_profile":False,"allow_backend_usage_read":False,
        "allow_claude_auth_status":False})
    return {"status":"staged_proposal","output":str(output),"binding":current.model_dump(),
            "model_confirmation":"pending" if project.unresolved else "explicit_decisions_recorded",
            "runtime_submissions":0,"check_submissions":0,"execution_allowed":False,
            "native_sandboxes":{"codex":codex_profile.native_sandbox,"claude":claude_profile.native_sandbox},
            "platform_qualified":False}


def _controls(store: CoordinatorStore,plan: StagePlan,profile: ValidatorProfile) -> ValidatorControls:
    from crewshal.bugfix_validator import _prelaunch_binding
    with store.transaction():
        _prelaunch_binding(store,run_id=plan.id,profile=profile,token=TOKEN)
    source=Path(profile.copy_root)/".crewshal-source-control"
    outside=store.directory.parent/(profile.id+"-excluded-canary")
    if source.exists() or outside.exists():
        raise ValueError("control canaries already exist; inspect the consumed operation")
    source.write_bytes(b"source control\n")
    outside.write_bytes(b"synthetic credential control\n")
    try:
        return capture_validator_controls(store,profile=profile,source_canary=source,outside_canary=outside,
                                          token=TOKEN,run_id=plan.id)
    finally:
        if source.is_file() and source.read_bytes()==b"source control\n":
            source.unlink()


def stage_step(output: Path,action: str,decision: Path | None=None,admission_id: str | None=None) -> dict[str,object]:
    """Perform exactly one explicit stage; inspection never replays an effect."""
    from crewshal.durable import CoordinatorStore
    from crewshal.bugfix_command import _read_regular

    output=output.resolve(strict=True)
    marker=output/"plan.json"
    info=marker.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or stat.S_IMODE(info.st_mode)!=0o600 or info.st_nlink!=1:
        raise ValueError("an owned private staged-plan marker is required")
    marked_plan=StagePlan.model_validate_json(_read_regular(marker,4194304))
    if marked_plan.output_root!=str(output):
        raise ValueError("staged-plan marker belongs to another output directory")
    state=output/"state"
    directory=state.lstat()
    database=(state/"coordinator.sqlite3").lstat()
    if (not stat.S_ISDIR(directory.st_mode) or directory.st_uid!=os.getuid()
            or stat.S_IMODE(directory.st_mode)!=0o700 or not stat.S_ISREG(database.st_mode)
            or database.st_uid!=os.getuid() or stat.S_IMODE(database.st_mode)!=0o600 or database.st_nlink!=1):
        raise ValueError("an existing owned private staged coordinator is required")
    with closing(CoordinatorStore(state)) as store:
        plans=store.records("stage_plan",StagePlan)
        if len(plans)!=1 or plans[0]!=marked_plan:
            raise ValueError("one retained staged plan is required")
        plan=plans[0]
        run,version=store.get("run",plan.id,Run)
        current=run.binding if run else plan.binding
        if action in {"approve-task","approve-candidate"}:
            if decision is None:
                raise ValueError("an explicit digest-bound owner decision file is required")
            approval=Approval.model_validate_json(_read_regular(decision,4194304))
            if approval.run_id!=plan.id or approval.binding!=current:
                raise ValueError("owner decision does not bind the exact current candidate")
            if action=="approve-task":
                if run is not None:
                    raise ValueError("initial owner decision already consumed")
                project=store.get("project",plan.project_id,ProjectModel)[0]
                preparation=store.get("bugfix_preparation",plan.id,BugfixPreparation)[0]
                if project is None or project.unresolved or preparation is None:
                    raise ValueError("explicit project fact decisions are required")
                tasks=store.records("task",Task)
                if len(tasks)!=1:
                    raise ValueError("one current staged task is required")
                task=tasks[0]
                store.create_run(Run(id=plan.id,task_id=task.id,binding=current),plan.project_id)
                store.acquire(plan.id,TOKEN)
            elif run is None or run.state!="frozen" or store.get("candidate_stage",plan.id,CandidateStage)[0] is None:
                raise ValueError("a protected candidate stage is required before fresh approval")
            store.owner_approval(approval)
            return {"status":"owner_decision_recorded","binding":current.model_dump(),"runtime_submissions":0}
        if action=="admit-native":
            if decision is None or run is None:
                raise ValueError("a current owner decision and explicit native admission file are required")
            admission=NativeAdmission.model_validate_json(_read_regular(decision,4194304))
            if (admission.run_id!=run.id or admission.binding!=current
                    or not any(a.run_id==run.id and a.binding==current for a in store.records("approval",Approval))):
                raise ValueError("native admission differs from the exact current approved scope")
            with store.transaction():
                if admission.recovery_review is not None:
                    from crewshal.bugfix_review import review_auth_recovery_profile

                    prior = store.get("native_profile",plan.review_profile,NativeProfile)[0]
                    if prior is None or not admission.allow_claude_auth_status or admission.allow_backend_usage_read:
                        raise ValueError("a review recovery requires its own Claude admission")
                    profiles = [review_auth_recovery_profile(store, run, prior, admission.recovery_review)]
                else:
                    profiles = [p for p in store.records("native_profile",NativeProfile)
                                if record_digest(p)==admission.profile]
                if (len(profiles)!=1 or record_digest(profiles[0])!=admission.profile
                        or admission.policy!=digest(profiles[0].seatbelt().encode())):
                    raise ValueError("native admission differs from the exact current approved scope")
                if admission.recovery_review is not None:
                    store._artifact(admission.profile, profiles[0].model_dump_json().encode())
                store._put("native_admission",admission.id,admission,0)
            return {"status":"native_admission_recorded","runtime_submissions":0}
        if action in {"baseline","check"}:
            if run is None:
                raise ValueError("explicit current task approval is required")
            identifier=plan.baseline_profile if action=="baseline" else plan.candidate_profile
            profile=store.get("validator_profile",identifier,ValidatorProfile)[0]
            assert profile is not None
            controls=_controls(store,plan,profile)
            permit=authorize_validator(store,run_id=run.id,current=current,profile=profile,controls=controls,token=TOKEN)
            preparation=store.get("bugfix_preparation",plan.id,BugfixPreparation)[0]
            staged=store.get("candidate_stage",plan.id,CandidateStage)[0]
            if action=="baseline":
                assert preparation is not None
                expected=preparation.initial
            else:
                if staged is None:
                    raise ValueError("the protected candidate is unavailable")
                expected=staged.snapshot
            observation,stdout,stderr=capture_validator_process(permit,expected,phase="baseline" if action=="baseline" else "candidate")
            if action=="baseline":
                assert preparation is not None
                baseline_receipt=capture_bugfix_baseline(store,run_id=run.id,project_id=plan.project_id,current=current,
                    expected_run_version=version,initial=expected,baseline_root=Path(profile.copy_root),observed=profile.definition,
                    observation=observation,stdout=stdout,stderr=stderr,profile=record_digest(profile),
                    environment=profile.definition.environment,toolchain=profile.definition.toolchain,
                    credential_free=True,network_disabled=True,token=TOKEN)
                return {"status":"expected_failure_captured","receipt":record_digest(baseline_receipt)}
            result=store.get("validator_check_capture",f"{run.id}:candidate",ValidatorCheckCapture)[0]
            assert result is not None
            passed=(observation.exit_code==0 and observation.termination is None and observation.tree_stopped
                    and observation.stdout_complete and observation.stderr_complete and observation.elapsed_seconds<=5)
            return {"status":"candidate_check_passed" if passed else "candidate_check_failed","capture":record_digest(result),
                    "full_qualification":False}
        if action=="implement":
            implementation_profile=store.get("native_profile",plan.implementation_profile,NativeProfile)[0]
            if implementation_profile is None or admission_id is None:
                raise ValueError("an exact native implementation profile and admission are required")
            if implementation_profile.effective_runtime == "claude":
                from crewshal.bugfix_review import capture_claude_implementation

                native_receipt = capture_claude_implementation(
                    store, run_id=plan.id, profile=implementation_profile, admission_id=admission_id, token=TOKEN,
                )
            else:
                native_receipt = capture_native(
                    store, run_id=plan.id, profile=implementation_profile, admission_id=admission_id,
                    attempt_id="r3-implementation", token=TOKEN,
                )
            if native_receipt.status!="completed":
                return {"status":"implementation_failed","capture":record_digest(native_receipt),"automatic_replay":False}
            staged=stage_candidate(store,run_id=plan.id,capture=native_receipt,profile=implementation_profile,
                                   snapshot_root=Path(plan.snapshot_root),token=TOKEN)
            return {"status":staged.state,"binding":staged.binding.model_dump(),"actual_model":native_receipt.actual_model,
                    "actual_provider":native_receipt.actual_provider,"descendant_ownership":"unknown"}
        if action in {"review", "read-review"}:
            from crewshal.bugfix_review import capture_candidate_review
            if admission_id is None:
                raise ValueError("a separate current candidate review admission is required")
            review_result=capture_candidate_review(store,plan_id=plan.id,profile_id=plan.review_profile,
                                            admission_id=admission_id,token=TOKEN,readback=action=="read-review")
            return {"status":review_result.status,"capture":record_digest(review_result),"actual_model":review_result.actual_model,
                    "actual_provider":review_result.actual_provider,"full_qualification":False}
        if action=="inspect":
            from crewshal.bugfix_review import BugfixReview
            return {"status":"inspection_only","run":run.model_dump() if run else None,
                "attempts":[a.model_dump() for a in store.records("attempt",Attempt)],
                "check_captures":[c.model_dump(mode="json") for c in store.records("validator_check_capture",ValidatorCheckCapture)],
                "native_captures":[c.model_dump(mode="json") for c in store.records("native_capture",NativeCapture)],
                "reviews":[c.model_dump(mode="json") for c in store.records("bugfix_review",BugfixReview)],
                "platform_qualified":False,"billing":"unknown","automatic_replay":False}
        raise ValueError("unknown staged action")
