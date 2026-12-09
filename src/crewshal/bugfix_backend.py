"""One fixed native app-server turn with same-process route and usage evidence.

This is a finite exchange, not a model tool loop. It sends one fresh thread and
one turn. It never retains raw configuration or account response values.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
import select
import subprocess
import time
from typing import Any, Callable, Literal

from crewshal import __version__
from crewshal.app_server import _constant, _pairs
from crewshal.bugfix_identity import codex_backend_model, codex_receipt_model
from crewshal.bugfix_native import NativeProfile, parse_initialize_capture
from crewshal.contracts import record_digest
from crewshal.model import digest
from crewshal.runtime import ProcessObservation, STREAM_BYTES

BACKEND = "https://chatgpt.com/backend-api/"
MODEL_ENDPOINT = BACKEND + "codex"
PROVIDER = {"name": "OpenAI", "wire_api": "responses", "requires_openai_auth": True,
            "supports_websockets": False, "request_max_retries": 0, "stream_max_retries": 0,
            "base_url": MODEL_ENDPOINT, "supports_standalone_web_search": False}
NULL_PROVIDER_FIELDS = frozenset({"model_catalog_url", "env_key", "env_key_instructions",
    "experimental_bearer_token", "auth", "gateway_oauth", "aws", "project_id", "location",
    "credential_file", "capabilities", "query_params", "http_headers", "env_http_headers",
    "stream_idle_timeout_ms", "websocket_connect_timeout_ms"})
FEATURES = {"hooks": False, "plugins": False, "apps": False, "multi_agent": False,
            "skip_host_skill_discovery": True, "skill_search": False, "skill_mcp_dependency_install": False}
NOTIFICATIONS = frozenset({"thread/started", "thread/status/changed", "turn/started", "turn/completed",
    "thread/tokenUsage/updated", "item/started", "item/completed", "item/agentMessage/delta",
    "item/reasoning/summaryTextDelta", "item/reasoning/summaryPartAdded", "item/reasoning/textDelta",
    "item/commandExecution/outputDelta", "item/fileChange/outputDelta"})
_STREAM_OPT_OUT = sorted(
    {"account/rateLimits/updated", "thread/tokenUsage/updated", "turn/diff/updated",
     "turn/plan/updated", "item/plan/delta", "item/fileChange/patchUpdated"}
    | {method for method in NOTIFICATIONS if method.startswith("item/")}
)
_DIAGNOSTIC_METHODS = NOTIFICATIONS | {
    "account/updated", "account/rateLimits/updated", "configWarning", "warning", "error",
    "deprecationNotice", "mcpServer/startupStatus/updated", "mcpServer/startupComplete",
    "model/rerouted", "skills/changed", "thread/closed", "remoteControl/status/changed",
    "model/verification", "modelProvider/authRecoveryStarted", "modelProvider/authRecoveryCompleted",
    "serverRequest/resolved", "model/safetyBuffering/updated", "guardianWarning",
} | set(_STREAM_OPT_OUT)

_RouteRefusalCode = Literal["config_unavailable", "route_authentication_mismatch", "customization_unresolved"]


class _RouteRefusal(ValueError):
    """Retain a static reason without retaining configuration values."""

    def __init__(self, code: _RouteRefusalCode) -> None:
        self.code = code
        super().__init__({
            "config_unavailable": "native effective config is unavailable",
            "route_authentication_mismatch": "native first-party route or managed authentication config differs",
            "customization_unresolved": "native custom instructions, hooks, skills, or MCP state is unresolved",
        }[code])


class _ProtocolRefusal(ValueError):
    """Keep structural failure evidence without copying free text from the server."""

    def __init__(
        self, kind: Literal["missing_reply", "unexpected_message", "rpc_rejected", "stream_limit"],
        *, method: object = None, rpc_code: object = None, stream: str | None = None,
    ) -> None:
        super().__init__(kind)
        self.evidence: dict[str, object] = {"kind": kind}
        if isinstance(method, str):
            if method in _DIAGNOSTIC_METHODS:
                self.evidence["method"] = method
            elif len(method) <= 128:
                self.evidence["method_digest"] = digest(method.encode())
        if type(rpc_code) is int and -(2**31) <= rpc_code < 2**31:
            self.evidence["rpc_code"] = rpc_code
        if stream in ("stdout", "stderr"):
            self.evidence["stream"] = stream


def _owned_lifecycle(rows: list[dict[str,Any]],thread_id: str,turn_id: str) -> list[dict[str,object]]:
    starts=[r for r in rows if r["method"]=="turn/started"]
    ends=[r for r in rows if r["method"]=="turn/completed"]
    if len(starts)!=1 or len(ends)!=1:
        raise ValueError("native turn lifecycle is missing or replayed")
    safe: list[dict[str,object]]=[]
    for row in rows:
        method,params=row["method"],row["params"]
        if method=="remoteControl/status/changed":
            safe.append({"method":method,"params":{"status":"disabled"}})
            continue
        thread=params.get("thread")
        observed=params.get("threadId",thread.get("id") if isinstance(thread,dict) else None)
        if observed!=thread_id or params.get("turnId",turn_id)!=turn_id:
            raise ValueError("native notification has missing or unrelated ownership")
        item: dict[str,object]={"method":method,"threadId":observed}
        if method in {"turn/started","turn/completed"}:
            turn=params.get("turn")
            if not isinstance(turn,dict) or turn.get("id")!=turn_id:
                raise ValueError("native turn lifecycle has unrelated ownership")
            item["turn"]={"id":turn_id,"status":turn.get("status"),"error":turn.get("error")}
            if method=="turn/completed" and (turn.get("status")!="completed" or turn.get("error") is not None):
                raise ValueError("native owned turn did not complete successfully")
        elif "turnId" in params:
            item["turnId"]=params["turnId"]
        safe.append(item)
    return safe


def _review_output(rows: list[dict[str, Any]], thread_id: str, turn_id: str) -> str:
    messages = []
    for row in rows:
        if row["method"] != "item/completed":
            continue
        params = row["params"]
        item = params.get("item")
        if (params.get("threadId") != thread_id or params.get("turnId") != turn_id
                or not isinstance(item, dict)
                or item.get("type") not in {"agentMessage", "reasoning", "userMessage"}):
            raise ValueError("review received an unowned or unsupported completed item")
        if item["type"] == "agentMessage" and item.get("phase") != "commentary":
            message = item.get("text")
            if not isinstance(message, str) or not message.strip():
                raise ValueError("review received an empty agent message")
            messages.append(message)
    if len(messages) != 1:
        raise ValueError("review requires one final agent message")
    return messages[0]


def codex_transcript_model(
    raw: bytes, thread_id: str, turn_id: str, profile: NativeProfile,
    *, stderr: bytes | None = None, stderr_digest: str | None = None,
) -> str | None:
    """Re-extract the native-reported model from a retained sanitized transcript.

    Origin still depends on the coordinator-owned producer and exact profile.
    """
    try:
        rows=json.loads(raw,object_pairs_hook=_pairs,parse_constant=_constant)
        if not isinstance(rows,list) or len(rows)!=7 or [r.get("id") for r in rows[:5]]!=[1,2,3,4,5]:
            return None
        route=rows[1]["result"]["config"]
        if (route.get("chatgpt_base_url")!=BACKEND or route.get("model_provider")!="crewshal_openai"
                or route.get("forced_login_method")!="chatgpt" or route.get("provider")!=PROVIDER
                or route.get("disabled_features")!=FEATURES
                or route.get("mcp_servers") != _mcp_readback(profile)
                or route.get("notify")!=[] or route.get("cloud_skills_enabled") is not False
                or rows[2]["result"]!={"requiresOpenaiAuth":True,"account":{"type":"chatgpt"}}
                or rows[3]["result"]["thread"]!={"id":thread_id,"turns":[]}
                or rows[4]["result"]["turn"]!={"id":turn_id} or rows[6].get("id")!=6):
            return None
        native=[]
        for row in rows[5]["lifecycle"]:
            params={key:value for key,value in row.items() if key!="method"}
            if row["method"]=="remoteControl/status/changed":
                params=row["params"]
            native.append({"method":row["method"],"params":params})
        _owned_lifecycle(native,thread_id,turn_id)
        usage = rows[6]["result"]
        backend_model = codex_backend_model(thread_id, usage)
        if profile.code_mode_host is None:
            return backend_model
        if (stderr is None or stderr_digest is None
                or not isinstance(usage, dict) or "threadUsage" not in usage):
            return None
        receipt_model = codex_receipt_model(stderr, stderr_digest, thread_id, turn_id)
        if usage["threadUsage"] is None or backend_model == receipt_model:
            return receipt_model
        return None
    except (ValueError,TypeError,KeyError,AttributeError):
        return None


def route_overrides() -> tuple[str, ...]:
    # Replace the entire provider table. Dotted merges could preserve old headers.
    table = ','.join(key+'='+json.dumps(value).lower() if isinstance(value,bool)
                     else key+'='+json.dumps(value) for key,value in PROVIDER.items())
    return (f'chatgpt_base_url={json.dumps(BACKEND)}', 'model_providers={crewshal_openai={'+table+'}}',
            "mcp_servers={}", "notify=[]", "cloud.skills.enabled=false",
            *(f"features.{name}={str(value).lower()}" for name,value in FEATURES.items()))


def _mcp_readback(profile: NativeProfile | None) -> dict[str, object]:
    if profile is None or not profile.disabled_mcp_servers:
        return {}
    return {"disabled_count": len(profile.disabled_mcp_servers), "profile": record_digest(profile)}


def route_metadata(payload: object, profile: NativeProfile | None = None) -> dict[str, object]:
    """Return exact nonsecret effective route fields, never raw config values."""
    if not isinstance(payload,dict) or not isinstance(payload.get("config"),dict):
        raise _RouteRefusal("config_unavailable")
    config = payload["config"]
    providers = config.get("model_providers")
    provider = providers.get("crewshal_openai") if isinstance(providers,dict) else None
    features = config.get("features")
    cloud = config.get("cloud")
    if (config.get("chatgpt_base_url") != BACKEND or config.get("model_provider") != "crewshal_openai"
            or config.get("forced_login_method") != "chatgpt" or not isinstance(provider,dict)
            or not set(PROVIDER)<=set(provider) or set(provider)-set(PROVIDER)-NULL_PROVIDER_FIELDS
            or any(provider[k] is not None for k in set(provider)-set(PROVIDER))
            or any(provider[k]!=v or type(provider[k]) is not type(v) for k,v in PROVIDER.items())):
        raise _RouteRefusal("route_authentication_mismatch")
    servers = config.get("mcp_servers")
    names = set(profile.disabled_mcp_servers) if profile is not None else set()
    if (not isinstance(servers, dict) or set(servers) != names
            or any(not isinstance(server, dict) or server.get("enabled") is not False
                   for server in servers.values())
            or config.get("notify")!=[]
            or not isinstance(features,dict) or any(features.get(k) is not v for k,v in FEATURES.items())
            or not isinstance(cloud,dict) or not isinstance(cloud.get("skills"),dict)
            or cloud["skills"].get("enabled") is not False
            or any(config.get(k) not in (None,"") for k in
                   ("instructions","developer_instructions","model_instructions_file","base_instructions"))):
        raise _RouteRefusal("customization_unresolved")
    return {"chatgpt_base_url":BACKEND,"model_provider":"crewshal_openai",
            "forced_login_method":"chatgpt","provider":dict(PROVIDER), "disabled_features":dict(FEATURES),
            "mcp_servers":_mcp_readback(profile),"notify":[],"cloud_skills_enabled":False}


@dataclass
class FixedTurnResult:
    observation: ProcessObservation
    transcript: bytes
    stderr: bytes
    raw_stdout_digest: str
    thread_id: str | None
    turn_id: str | None
    route: dict[str,object]
    config_digest: str | None
    account_digest: str | None
    usage_digest: str | None
    backend_model: str | None
    completed: bool


class _FiniteCapture:
    def __init__(self, process: subprocess.Popen[bytes], deadline: float):
        assert process.stdin and process.stdout and process.stderr
        self.process, self.deadline = process, deadline
        self.stdout, self.stderr, self.pending = b"", b"", b""
        self.fds = {process.stdout.fileno():"stdout",process.stderr.fileno():"stderr"}
        self.notifications: list[dict[str,Any]] = []
        self.warning_thread_id: str | None = None
        os.set_blocking(process.stdin.fileno(),False)

    def pump(self, write: bytes = b"") -> int:
        assert self.process.stdin
        remaining = self.deadline-time.monotonic()
        if remaining <= 0:
            raise TimeoutError("fixed native exchange deadline exceeded")
        readable,writable,_ = select.select(list(self.fds),[self.process.stdin.fileno()] if write else [],[],remaining)
        if not readable and not writable:
            raise TimeoutError("fixed native exchange deadline exceeded")
        for fd in readable:
            data = os.read(fd,4096)
            if not data:
                self.fds.pop(fd)
                continue
            name = self.fds[fd]
            current = getattr(self,name)
            setattr(self,name,(current+data)[:STREAM_BYTES])
            if len(current)+len(data)>STREAM_BYTES:
                raise _ProtocolRefusal("stream_limit", stream=name)
            if name=="stdout":
                self.pending += data
        return os.write(self.process.stdin.fileno(),write[:4096]) if writable else 0

    def send(self, identifier: int | None, method: str, params: dict[str,object]) -> None:
        row: dict[str,object] = {"method":method,"params":params}
        if identifier is not None:
            row["id"] = identifier
        data = (json.dumps(row,separators=(',',':'))+'\n').encode()
        if len(data)>STREAM_BYTES:
            raise ValueError("fixed native request limit exceeded")
        while data:
            data=data[self.pump(data):]

    def row(self) -> dict[str,Any]:
        while b"\n" not in self.pending:
            if self.process.stdout is None or self.process.stdout.fileno() not in self.fds:
                raise _ProtocolRefusal("missing_reply")
            self.pump()
        line,self.pending = self.pending.split(b"\n",1)
        value=json.loads(line,object_pairs_hook=_pairs,parse_constant=_constant)
        if not isinstance(value,dict):
            raise _ProtocolRefusal("unexpected_message")
        return value

    def notification(self,row: dict[str,Any]) -> None:
        if (set(row)-{"method","params","emittedAtMs"} or "method" not in row
                or not isinstance(row.get("params"),dict) or len(self.notifications)>=1024):
            raise _ProtocolRefusal("unexpected_message", method=row.get("method"))
        if row["method"]=="remoteControl/status/changed":
            dummy={"id":1,"result":{"userAgent":"notification-validation","codexHome":"/unused",
                   "platformFamily":"unix","platformOs":"macos"}}
            parse_initialize_capture((json.dumps(dummy)+'\n'+json.dumps(row)+'\n').encode(),"/unused")
            if row["params"]["status"]!="disabled":
                raise ValueError("remote native control must remain disabled")
        elif row["method"] == "warning":
            params = row["params"]
            if (self.warning_thread_id is None or params.get("threadId") != self.warning_thread_id
                    or set(params) != {"threadId", "message"}
                    or not isinstance(params["message"], str) or len(params["message"]) > 4096):
                raise _ProtocolRefusal("unexpected_message", method="warning")
            row = {"method": "warning", "params": {"threadId": self.warning_thread_id}}
        elif not isinstance(row["method"], str) or row["method"] not in NOTIFICATIONS:
            raise _ProtocolRefusal("unexpected_message", method=row["method"])
        self.notifications.append(row)

    def response(self,identifier: int) -> dict[str,Any]:
        account_update_seen = False
        while True:
            row=self.row()
            if "id" in row:
                if (set(row) == {"id", "error"} and type(row["id"]) is int
                        and row["id"] == identifier and isinstance(row["error"], dict)):
                    raise _ProtocolRefusal("rpc_rejected", rpc_code=row["error"].get("code"))
                if (set(row)!={"id","result"} or type(row["id"]) is not int
                        or row["id"]!=identifier or not isinstance(row["result"],dict)):
                    raise _ProtocolRefusal("unexpected_message", method=row.get("method"))
                return row["result"]
            if identifier == 3 and row.get("method") == "account/updated":
                # This advisory message can precede the managed account reply.
                # Keep its values out of the transcript and require the reply.
                params = row.get("params")
                if (account_update_seen or set(row) - {"method", "params", "emittedAtMs"}
                        or not isinstance(params, dict) or set(params) - {"authMode", "planType"}
                        or params.get("authMode") not in (None, "chatgpt")
                        or (params.get("planType") is not None
                            and (not isinstance(params["planType"], str) or len(params["planType"]) > 64))
                        or ("emittedAtMs" in row
                            and (type(row["emittedAtMs"]) is not int or row["emittedAtMs"] < 0))):
                    raise ValueError("unexpected managed account notification")
                account_update_seen = True
                continue
            self.notification(row)


def run_fixed_turn(profile: NativeProfile,prompt: bytes,policy: str,acknowledge: Callable[[int],None]) -> FixedTurnResult:
    """Own one native process from config readback through terminal backend usage."""
    from crewshal.supervised import _close_streams,_stop_group
    from crewshal.review import ReviewReport

    start,clock=datetime.now(timezone.utc),time.monotonic()
    process=None
    capture=None
    thread_id=turn_id=config_digest=account_digest=usage_digest=backend_model=None
    route: dict[str,object]={}
    completed=False
    termination: Literal["timeout", "refusal", "cancelled"] | None = None
    observation=None
    transcript: list[dict[str,object]]=[]
    safe_initialize: dict[str,object] = {}
    safe_thread: dict[str,object] = {}
    usage: dict[str,Any] | None = None
    phase = "launch"
    refusal_code: _RouteRefusalCode | None = None
    protocol_failure: dict[str, object] | None = None
    review = profile.role == "review"
    opt_out = [method for method in _STREAM_OPT_OUT if not review or method != "item/completed"]
    try:
        process=subprocess.Popen(["/usr/bin/sandbox-exec","-p",policy,*profile.argv()],cwd=profile.candidate_root,
            env=profile.environment,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            close_fds=True,start_new_session=True)
        acknowledge(process.pid)
        capture=_FiniteCapture(process,clock+profile.deadline_seconds)
        phase = "initialize"
        capture.send(1,"initialize",{"clientInfo":{"name":"crewshal-r3","version":__version__},
                                    "capabilities":{"experimentalApi":False,
                                                    "optOutNotificationMethods":opt_out}})
        reply=capture.response(1)
        parse_initialize_capture((json.dumps({"id":1,"result":reply})+'\n').encode(),profile.environment["CODEX_HOME"])
        if not reply["userAgent"].startswith("crewshal-r3/0.167.0 "):
            raise ValueError("native app-server producer version differs from the pinned profile")
        safe_initialize=reply
        capture.send(None,"initialized",{})
        phase = "config/read"
        capture.send(2,"config/read",{"includeLayers":False,"cwd":profile.candidate_root})
        reply=capture.response(2)
        config_digest=digest(json.dumps(reply,sort_keys=True).encode())
        route=route_metadata(reply,profile)
        phase = "account/read"
        capture.send(3,"account/read",{"refreshToken":False})
        reply=capture.response(3)
        account_digest=digest(json.dumps(reply,sort_keys=True).encode())
        if reply.get("requiresOpenaiAuth") is not True or not isinstance(reply.get("account"),dict) or reply["account"].get("type")!="chatgpt":
            raise ValueError("native managed ChatGPT authentication is unavailable")
        phase = "thread/start"
        capture.send(4,"thread/start",{"model":profile.requested_model,"modelProvider":"crewshal_openai",
            "cwd":profile.candidate_root,"approvalPolicy":"never","approvalsReviewer":"user",
            "sandbox":"danger-full-access","ephemeral":True})
        reply=capture.response(4)
        thread=reply.get("thread")
        if (not isinstance(thread,dict) or not isinstance(thread.get("id"),str) or not thread["id"].strip()
                or thread["id"].strip()!=thread["id"] or len(thread["id"])>128
                or reply.get("approvalPolicy")!="never" or reply.get("approvalsReviewer")!="user"
                or reply.get("cwd")!=profile.candidate_root or reply.get("modelProvider")!="crewshal_openai"
                or reply.get("model")!=profile.requested_model
                or reply.get("sandbox")!={"type":"dangerFullAccess"} or thread.get("turns")!=[]):
            raise ValueError("native fresh thread or execution policy readback differs")
        thread_id=thread["id"]
        capture.warning_thread_id = thread_id
        safe_thread={"id":4,"result":{"thread":{"id":thread_id,"turns":[]},"cwd":reply["cwd"],
            "approvalPolicy":reply["approvalPolicy"],"approvalsReviewer":reply["approvalsReviewer"],
            "sandbox":reply["sandbox"],"modelProvider":reply["modelProvider"],"configuredModel":reply.get("model")}}
        phase = "turn/start"
        turn_params: dict[str, object] = {
            "threadId": thread_id, "input": [{"type": "text", "text": prompt.decode(), "text_elements": []}],
        }
        if review:
            turn_params["outputSchema"] = ReviewReport.model_json_schema()
        capture.send(5, "turn/start", turn_params)
        reply=capture.response(5)
        turn=reply.get("turn")
        if not isinstance(turn,dict) or not isinstance(turn.get("id"),str) or not turn["id"].strip() or len(turn["id"])>128:
            raise ValueError("native turn acknowledgement is unavailable")
        turn_id=turn["id"]
        phase = "turn/completed"
        while not any(row["method"]=="turn/completed" for row in capture.notifications):
            capture.notification(capture.row())
        _owned_lifecycle(capture.notifications,thread_id,turn_id)
        capture.send(6,"account/usage/read",{"threadId":thread_id})
        phase = "account/usage/read"
        reply=capture.response(6)
        usage=reply
        usage_digest=digest(json.dumps(reply,sort_keys=True).encode())
        backend_model=codex_backend_model(thread_id,reply)
        assert process.stdin
        process.stdin.close()
        while capture.fds:
            capture.pump()
        while capture.pending.strip():
            capture.notification(capture.row())
        lifecycle=_owned_lifecycle(capture.notifications,thread_id,turn_id)
        lifecycle_record: dict[str, object] = {"lifecycle": lifecycle}
        if review:
            lifecycle_record["review_output"] = _review_output(capture.notifications, thread_id, turn_id)
        cleanup=_stop_group(process,clock+profile.deadline_seconds,5)
        completed=process.returncode==0 and not cleanup.get("timed_out")
        transcript=[{"id":1,"result":safe_initialize},
            {"id":2,"result":{"config":route},"omitted_response_digest":config_digest},
            {"id":3,"result":{"requiresOpenaiAuth":True,"account":{"type":"chatgpt"}},"omitted_response_digest":account_digest},
            safe_thread,{"id":5,"result":{"turn":{"id":turn_id}}},lifecycle_record,
            {"id":6,"result":usage,"native_reported_counters":True,"invoice_evidence":False}]
        observation=ProcessObservation(started=start,ended=datetime.now(timezone.utc),elapsed_seconds=time.monotonic()-clock,
            exit_code=process.returncode,stdout_complete=True,stderr_complete=True,tree_stopped=False)
    except KeyboardInterrupt:
        termination="cancelled"
        backend_model=None
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,AttributeError) as error:
        termination="timeout" if time.monotonic()>=clock+profile.deadline_seconds else "refusal"
        if isinstance(error,_RouteRefusal):
            refusal_code=error.code
        if isinstance(error, _ProtocolRefusal):
            protocol_failure = error.evidence
        backend_model=None
    finally:
        if process is not None:
            if process.poll() is None:
                _stop_group(process,time.monotonic(),5,force=True)
            _close_streams(process)
        if observation is None:
            observation=ProcessObservation(started=start,ended=datetime.now(timezone.utc),elapsed_seconds=time.monotonic()-clock,
                exit_code=process.returncode if process else None,termination=termination or "interrupted",
                stdout_complete=False,stderr_complete=False,tree_stopped=False)
        if not transcript:
            transcript=[{"last_phase":phase,"termination":termination,"refusal_code":refusal_code,
                         "protocol_failure":protocol_failure,
                         "route":route,"config_response":config_digest,
                         "account_response":account_digest,"usage_response":usage_digest,"thread_id":thread_id,"turn_id":turn_id,
                         "initialize":safe_initialize,"thread_start":safe_thread,"usage":usage,
                         "notification_ownership":[{"method":r.get("method"),"threadId":r.get("params",{}).get("threadId"),
                             "turnId":r.get("params",{}).get("turnId")} for r in (capture.notifications if capture else [])]}]
    return FixedTurnResult(observation=observation,transcript=(json.dumps(transcript,sort_keys=True)+'\n').encode(),
        stderr=capture.stderr if capture else b"",raw_stdout_digest=digest(capture.stdout if capture else b""),
        thread_id=thread_id,turn_id=turn_id,route=route,config_digest=config_digest,account_digest=account_digest,
        usage_digest=usage_digest,backend_model=backend_model,completed=completed)
