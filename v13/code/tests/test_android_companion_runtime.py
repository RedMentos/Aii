import base64
import copy
import hashlib
import json
import sqlite3
import importlib.util
from pathlib import Path
import types

import pytest

from v13 import android_control, android_outcomes, android_companion_runtime, jefbridge
from v13.enlightened_space import EnlightenedSpace
from v13.contracts import packet
from v13.android_companion_runtime import AndroidCompanionController
from v13.android_capabilities import CapabilityRegistry, CapabilityRegistryError
from v13.store import Store

_ORIGINAL_INTERACTIVE_LOCAL_TTY = android_companion_runtime._is_interactive_local_tty


@pytest.fixture(autouse=True)
def _interactive_local_tty(monkeypatch):
    monkeypatch.setattr(android_companion_runtime, "_is_interactive_local_tty", lambda: True)



def _staged_operator(runtime):
    """Load the exact :android dispatcher that the pinned stage overlay installs."""
    code_dir = Path(__file__).resolve().parents[1]
    overlay_path = code_dir / "scripts" / "integrated_android_ui_runtime_candidate_20261127.py"
    spec = importlib.util.spec_from_file_location("v14_android_operator_overlay_test", overlay_path)
    assert spec is not None and spec.loader is not None
    overlay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(overlay)
    operator_path = code_dir / "v13" / "operator.py"
    patched = overlay._patch_operator(operator_path.read_bytes())
    module = types.ModuleType("v13._android_operator_test")
    module.__package__ = "v13"
    module.__file__ = str(operator_path)
    exec(compile(patched, str(operator_path), "exec"), module.__dict__)
    return module.Operator(runtime)


PUBLIC_KEY = bytes.fromhex(
    "046b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296"
    "4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5"
)
KEY_ID = "698bea63dc44a344663ff1429aea10842df27b6b991ef25866b2c6c02cdcc5be"
PUBLIC_KEY_INFO = {
    "schema": "v14.android-companion-public-key/1",
    "algorithm": "ECDSA_P256_SHA256",
    "key_id": KEY_ID,
    "public_key_sec1_base64": base64.b64encode(PUBLIC_KEY).decode("ascii"),
    "key_storage_status": "ANDROID_KEYSTORE_SOFTWARE_BACKED",
}
BODY = {
    "schema": "v14.android-companion-receipt/1",
    "nonce": "1" * 32,
    "action_id": "2" * 32,
    "capability": "launch_app",
    "digest": "0e1b8771ccce5e24b8dcfd99466b6e553413dc684f3ef3cd4c3da52ad52d6b15",
    "issued_at": 999,
    "expires_at": 1030,
    "status": "DISPATCHED_UNVERIFIED",
    "local_consent": True,
    "observed": False,
    "os_permission_status": "NOT_REQUIRED_FOR_LAUNCH_APP",
    "key_storage_status": "ANDROID_KEYSTORE_SOFTWARE_BACKED",
    "key_id": KEY_ID,
}
SUCCESS_RECEIPT = {
    "body": BODY,
    "key_id": KEY_ID,
    "signature": "MEUCIQCj6DaMCL0/ofDX/AxaFXbnT+ItjasEn7c0HNpRmsW28AIgQ6UwgRkmD46+1dAyhr1NOR6tBMlnER7j/f6Lz9RiKBI=",
}
def _sign_test_body(body):
    """Sign a test-only receipt with private scalar 1 (fixture public key is P-256 G)."""
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    order = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
    generator_x = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
    r = generator_x
    s = (int.from_bytes(hashlib.sha256(raw).digest(), "big") + r) % order
    if s == 0:
        raise AssertionError("test fixture produced an invalid ECDSA scalar")

    def der_integer(value):
        encoded = value.to_bytes((value.bit_length() + 7) // 8, "big")
        if encoded[0] & 0x80:
            encoded = bytes([0]) + encoded
        return bytes([2, len(encoded)]) + encoded

    payload = der_integer(r) + der_integer(s)
    signature = bytes([0x30, len(payload)]) + payload
    return base64.b64encode(signature).decode("ascii")
def _ui_frame_receipt(frame):
    nonce = "a" * 32
    body = {
        "schema": "v14.android-ui-frame-receipt/1",
        "nonce": nonce,
        "frame_token": "b" * 32,
        "source_id": "ui-" + nonce,
        "capture_session_id": "mp-" + nonce,
        "consent_receipt_ref": "mp-" + nonce,
        "capture_method": "MEDIA_PROJECTION",
        "capture_scope": "FULL_DISPLAY",
        "api_level": 33,
        "clock": "ELAPSED_REALTIME",
        "event_kind": "SCREEN_FRAME_AVAILABLE",
        "start_ms": 100,
        "end_ms": 120,
        "finality": "FINAL",
        "action_authority": False,
        "learning_authority": False,
        "raw_capture_persisted": False,
        "frame_sha256": hashlib.sha256(frame).hexdigest(),
        "frame_bytes": len(frame),
        "frame_width": 2,
        "frame_height": 2,
        "frame_format": "image/jpeg",
        "issued_at": 1000,
        "expires_at": 1030,
        "key_storage_status": "ANDROID_KEYSTORE_SOFTWARE_BACKED",
        "key_id": KEY_ID,
    }
    return {
        "body": body,
        "key_id": KEY_ID,
        "signature": _sign_test_body(body),
    }


DENIAL_BODY = {**BODY, "nonce": "3" * 32, "status": "USER_DENIED", "local_consent": False}
DENIAL_RECEIPT = {
    "body": DENIAL_BODY,
    "key_id": KEY_ID,
    "signature": "MEYCIQCYn0+HoA+9gtJtrgVHZQKBjFyYZYlx8rZCwrGmXW1l+QIhALh6j5POEMCWZ/+3Kv0o2b6SwLHze1CATCRbGHjZhkgQ",
}


class RuntimeStub:
    def __init__(self, home):
        self.home = home
        self.store = Store(home)
        self.session = self.store.new_session()
        self.cfg = {"learning_mode": "RECORD_ONLY"}
        self.idle_checks = 0

    def require_idle(self):
        self.idle_checks += 1


def capability_snapshot(*, enabled=True, paired=True, screen_capture_ready=False):
    launch_status = (
        "OFF_TERMUX_NOT_PAIRED"
        if not paired
        else ("READY_WITH_PER_ACTION_CONSENT" if enabled else "OFF_STOP_SWITCH")
    )
    capabilities = [{
        "capability": "launch_app",
        "status": launch_status,
        "reason": "Explicit foreground approval; dispatch is not foreground observation",
        "provider": "PACKAGE_MANAGER_LAUNCH_INTENT",
        "per_action_consent": True,
        "android_os_permission_required": False,
        "result_observed": False,
        "learning_authority": False,
    }, {
        "capability": "open_url",
        "status": launch_status,
        "reason": "HTTPS ACTION_VIEW after visible per-action approval; browser result is not observed",
        "provider": "ANDROID_ACTION_VIEW_HTTPS",
        "per_action_consent": True,
        "android_os_permission_required": False,
        "result_observed": False,
        "learning_authority": False,
    }]
    for name in ("audio_capture", "observe_ui", "screen_capture", "tap", "swipe", "type_text", "back"):
        if name == "screen_capture" and screen_capture_ready:
            capture_status = (
                "OFF_TERMUX_NOT_PAIRED"
                if not paired
                else ("READY_WITH_PER_SESSION_OS_CONSENT" if enabled else "OFF_STOP_SWITCH")
            )
            capabilities.append({
                "capability": name,
                "status": capture_status,
                "reason": "One frame only; Android OS consent is required for every session",
                "provider": "MEDIA_PROJECTION_ONE_SHOT",
                "per_action_consent": True,
                "android_os_permission_required": True,
                "result_observed": True,
                "learning_authority": False,
            })
        else:
            capabilities.append({
                "capability": name,
                "status": "OFF_NOT_IMPLEMENTED",
                "reason": "Provider is not implemented",
                "provider": "NONE",
                "per_action_consent": False,
                "android_os_permission_required": name == "audio_capture",
                "result_observed": False,
                "learning_authority": False,
            })
    return {
        "schema": "v14.android-capability-registry/1",
        "android_api": 33,
        "enabled": enabled,
        "termux_paired": paired,
        "capabilities": capabilities,
        "network_enabled": False,
        "shell_enabled": False,
        "model_authority": False,
    }


class FakeTransport:
    def __init__(self, receipt=None, *, enabled=True, paired=True, capability_override=None):
        self.receipt = receipt
        self.enabled = enabled
        self.paired = paired
        self.capability_override = capability_override
        self.submitted = []
        self.pending_items = []
        self.cancelled = []

    def public_key(self):
        return dict(PUBLIC_KEY_INFO)

    def capabilities(self):
        if self.capability_override is not None:
            return copy.deepcopy(self.capability_override)
        return capability_snapshot(enabled=self.enabled, paired=self.paired)

    def submit(self, request):
        self.submitted.append(request)
        pending = {
            "action_id": request["action_id"],
            "capability": request["capability"],
            "expires_at_ms": int(request["expires_at"] * 1000),
        }
        if "package" in request["args"]:
            pending["package"] = request["args"]["package"]
        elif "url" in request["args"]:
            from v13.android_url import https_host
            pending["url_host"] = https_host(request["args"]["url"])
        self.pending_items.append(pending)
        return {"status": "PENDING_USER_APPROVAL", "action_id": request["action_id"]}

    def outcome(self, action_id):
        if self.receipt is None:
            return {"status": "NOT_READY", "action_id": action_id}
        return {"status": "READY", "action_id": action_id, "receipt": self.receipt}

    def cancel(self, action_id):
        self.pending_items = [item for item in self.pending_items if item["action_id"] != action_id]
        self.cancelled.append(action_id)
        return {"status": "CANCELLED", "action_id": action_id}

    def pending(self):
        return {"status": "OK", "pending": list(self.pending_items)}


class FakeFrameTransport(FakeTransport):
    def __init__(self, frame, receipt):
        super().__init__(
            enabled=True, paired=True,
            capability_override=capability_snapshot(screen_capture_ready=True),
        )
        self.frame = frame
        self.frame_receipt = receipt
        self.frame_read_calls = 0

    def screen_frame_status(self):
        return {
            "status": "FRAME_READY",
            "receipt": self.frame_receipt,
            "frame_uri": "content://com.redmentos.v14.companion/ui-frame/" + "b" * 32,
            "expires_in_ms": 15000,
        }

    def read_frame(self, uri, *, max_bytes):
        self.frame_read_calls += 1
        assert uri.endswith("b" * 32)
        assert len(self.frame) <= max_bytes
        return self.frame


def make_runtime(tmp_path):
    home = tmp_path / "runtime"
    (home / "data" / "db").mkdir(parents=True)
    (home / "data" / "blobs").mkdir(parents=True)
    return RuntimeStub(home)


def test_frame_status_is_signed_read_only_and_does_not_consume_frame_or_nonce(tmp_path):
    frame = b"jpeg"
    transport = FakeFrameTransport(frame, _ui_frame_receipt(frame))
    runtime = make_runtime(tmp_path)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1001)
    controller.trust(KEY_ID, True)
    runtime._android_companion_controller = controller

    result = json.loads(_staged_operator(runtime).run(":android frame-status"))

    assert result["status"] == "FRAME_READY"
    assert result["frame_sha256_prefix"] == hashlib.sha256(frame).hexdigest()[:12]
    assert result["expires_in_ms"] == 15000
    assert result["action_authority"] is False
    assert result["learning_authority"] is False
    assert result["raw_capture_persisted"] is False
    assert transport.frame_read_calls == 0
    with sqlite3.connect(controller.ui_frame_verifier_path) as db:
        assert db.execute("SELECT COUNT(*) FROM used_ui_frame_receipts").fetchone()[0] == 0

    controller.broker.close()
    runtime.store.close()


def test_frame_status_requires_explicit_pinned_companion_key(tmp_path):
    runtime = make_runtime(tmp_path)
    transport = FakeFrameTransport(b"jpeg", _ui_frame_receipt(b"jpeg"))
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1001)
    with pytest.raises(android_control.ControlDenied, match="not pinned"):
        controller.frame_status()
    assert transport.frame_read_calls == 0
    controller.broker.close()
    runtime.store.close()


def test_capability_registry_accepts_only_the_current_native_inventory(tmp_path):
    raw = capability_snapshot()
    registry = CapabilityRegistry.parse(raw)
    assert registry.android_api == 33
    assert registry.require_ready("launch_app").per_action_consent is True
    assert registry.capability("observe_ui").status == "OFF_NOT_IMPLEMENTED"
    assert registry.capability("screen_capture").provider == "NONE"
    assert registry.network_enabled is False
    assert registry.shell_enabled is False
    assert registry.model_authority is False

    runtime = make_runtime(tmp_path)
    controller = AndroidCompanionController(runtime, transport=FakeTransport())
    assert json.loads(controller.capabilities()) == raw
    controller.broker.close()
    runtime.store.close()


@pytest.mark.parametrize("mutation", [
    lambda value: value.update(network_enabled=True),
    lambda value: value.update(shell_enabled=True),
    lambda value: value.update(model_authority=True),
    lambda value: value.update(android_api=True),
    lambda value: value["capabilities"][0].update(per_action_consent=False),
    lambda value: value["capabilities"][0].update(learning_authority=True),
    lambda value: value["capabilities"][0].update(result_observed=True),
    lambda value: value["capabilities"][2].update(
        status="READY_WITH_PER_ACTION_CONSENT",
        provider="ACCESSIBILITY_SERVICE",
        per_action_consent=True,
    ),
    lambda value: value["capabilities"].pop(),
    lambda value: value["capabilities"].append(copy.deepcopy(value["capabilities"][0])),
])
def test_capability_registry_rejects_malformed_or_escalated_snapshots(mutation):
    raw = capability_snapshot()
    mutation(raw)
    with pytest.raises(CapabilityRegistryError):
        CapabilityRegistry.parse(raw)


def test_invalid_capability_snapshot_fails_closed_before_intent_or_dispatch(tmp_path):
    raw = capability_snapshot()
    raw["model_authority"] = True
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(capability_override=raw)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    visible = json.loads(controller.capabilities())
    assert visible["status"] == "INVALID_CAPABILITY_REGISTRY"
    assert visible["fail_closed"] is True
    with pytest.raises(android_control.ControlDenied, match="hard boundary"):
        controller.launch("com.example.app", True)
    assert transport.submitted == []
    assert runtime.store.rows("SELECT id FROM packets WHERE kind='ActionIntent'", ()) == []
    controller.broker.close()
    runtime.store.close()


def test_unpaired_registry_never_dispatches_launch_app(tmp_path):
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(paired=False)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    with pytest.raises(android_control.ControlDenied, match="paired and enabled"):
        controller.launch("com.example.app", True)
    assert transport.submitted == []
    assert runtime.store.rows("SELECT id FROM packets WHERE kind='ActionIntent'", ()) == []
    controller.broker.close()
    runtime.store.close()


def test_pair_pin_launch_and_signed_receipt_are_tty_driven_and_non_authoritative(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(SUCCESS_RECEIPT)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)

    assert json.loads(controller.status())["broker_stopped"] is True
    pair = json.loads(controller.pair())
    assert pair["key_id"] == KEY_ID
    assert pair["key_auto_trusted"] is False
    with pytest.raises(android_control.ControlDenied):
        controller.trust(KEY_ID, False)
    assert json.loads(controller.trust(KEY_ID, True))["status"] == "PINNED"

    with pytest.raises(android_control.ControlDenied):
        controller.launch("com.example.app", False)
    pending = json.loads(controller.launch("com.example.app", True))
    assert pending["status"] == "PENDING_USER_APPROVAL"
    assert pending["companion_approval_required"] is True
    assert pending["device_execution_claimed"] is False
    request = transport.submitted[0]
    assert request["capability"] == "launch_app"
    assert request["permission_bypass"] is False
    assert request["model_authority"] is False
    assert request["companion_local_consent_required"] is True
    assert request["android_os_permission_required"] is False
    assert request["local_approval"] == "CALLER_ASSERTED_LOCAL_UI_CONFIRMATION"

    recorded = json.loads(controller.poll(pending["action_id"]))
    assert recorded["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recorded["observed"] is False
    assert recorded["t8_authoritative"] is False
    assert recorded["world_learning_eligible"] is False
    assert json.loads(controller.poll(pending["action_id"]))["status"] == "ALREADY_FINAL"

    packet = runtime.store.one("SELECT kind,payload FROM packets WHERE id=?", (recorded["packet_id"],))
    assert packet["kind"] == "ActionOutcome"
    actual = json.loads(packet["payload"])["actual"]
    assert actual["auth_scheme"] == "ECDSA_P256_SHA256_ANDROID_KEYSTORE"
    assert actual["observed"] is False
    assert actual["world_learning_eligible"] is False
    assert runtime.idle_checks == 4
    runtime.store.close()
    controller.broker.close()


def test_signed_denial_is_persisted_and_stop_cancels_pending_requests(tmp_path, monkeypatch):
    ids = iter(["2" * 32, "5" * 32])
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: next(ids))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(DENIAL_RECEIPT)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    denied = json.loads(controller.launch("com.example.app", True))
    result = json.loads(controller.poll(denied["action_id"]))
    assert result["status"] == "COMPANION_USER_DENIED"
    assert result["observed"] is False
    assert result["t8_authoritative"] is False

    second = json.loads(controller.launch("com.example.other", True))
    stopped = json.loads(controller.stop())
    assert stopped["status"] == "LOCAL_BROKER_STOPPED"
    assert second["action_id"] in transport.cancelled
    assert controller.broker.stopped is True
    runtime.store.close()
    controller.broker.close()


def test_key_rotation_and_disabled_companion_fail_closed(tmp_path):
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(enabled=False)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    with pytest.raises(android_control.ControlDenied, match="paired and enabled"):
        controller.launch("com.example.app", True)
    transport.public_key = lambda: {
        **PUBLIC_KEY_INFO,
        "key_id": "0" * 64,
    }
    with pytest.raises(android_control.ControlDenied, match="fingerprint mismatch"):
        controller.launch("com.example.app", True)
    runtime.store.close()
    controller.broker.close()


def test_operator_refuses_model_origin_for_android_control(tmp_path):
    runtime = make_runtime(tmp_path)
    with pytest.raises(ValueError, match="lokale Operator-Eingaben"):
        _staged_operator(runtime).run(":android status", origin="MODEL")
    runtime.store.close()



def test_submit_timeout_with_unconfirmed_remote_cancel_keeps_receipt_pollable(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))

    class AmbiguousTransport(FakeTransport):
        def submit(self, request):
            super().submit(request)
            raise TimeoutError("ack lost after remote commit")

        def cancel(self, action_id):
            self.cancelled.append(action_id)
            raise TimeoutError("remote cancellation not confirmed")

    runtime = make_runtime(tmp_path)
    transport = AmbiguousTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    submitted = json.loads(controller.launch("com.example.app", True))
    action_id = "2" * 32
    assert submitted["status"] == "SUBMIT_UNCERTAIN"
    assert submitted["action_id"] == action_id
    assert controller.broker.action_state(action_id) == "SUBMIT_UNCERTAIN"

    transport.receipt = SUCCESS_RECEIPT
    polled = json.loads(controller.poll(action_id))
    assert polled["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert controller.broker.action_state(action_id) == "RECEIPT_VERIFIED"
    runtime.store.close()
    controller.broker.close()


def test_cancel_timeout_and_stop_do_not_finalize_an_ambiguous_remote_action(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.launch("com.example.app", True))
    action_id = pending["action_id"]

    def timeout_cancel(_action_id):
        raise TimeoutError("remote cancel acknowledgement lost")

    transport.cancel = timeout_cancel
    cancelled = json.loads(controller.cancel(action_id))
    assert cancelled["status"] == "SUBMIT_UNCERTAIN"
    assert controller.broker.action_state(action_id) == "SUBMIT_UNCERTAIN"

    stopped = json.loads(controller.stop())
    assert stopped["status"] == "LOCAL_BROKER_STOPPED"
    assert action_id in stopped["uncertain_action_ids"]
    assert controller.broker.action_state(action_id) == "SUBMIT_UNCERTAIN"
    runtime.store.close()
    controller.broker.close()


def test_mismatched_submit_ack_cancels_local_and_remote_action(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))

    class MismatchedAckTransport(FakeTransport):
        def submit(self, request):
            super().submit(request)
            return {"status": "PENDING_USER_APPROVAL", "action_id": "f" * 32}

    runtime = make_runtime(tmp_path)
    transport = MismatchedAckTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    with pytest.raises(android_control.ControlDenied, match="exact action id"):
        controller.launch("com.example.app", True)

    action_id = "2" * 32
    assert transport.cancelled == [action_id]
    assert controller.broker.action_state(action_id) == "CANCELLED"
    runtime.store.close()
    controller.broker.close()


def test_action_intent_history_is_session_scoped_restartable_and_non_authoritative(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(SUCCESS_RECEIPT)
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    pending = json.loads(controller.launch("com.example.private_app", True))
    action_id = pending["action_id"]
    # Bind the signed fixture to this exact request. Reusing SUCCESS_RECEIPT
    # would correctly fail because its digest belongs to com.example.app.
    request = transport.submitted[-1]
    body = {
        **BODY,
        "action_id": action_id,
        "digest": request["digest"],
        "nonce": "7" * 32,
    }
    transport.receipt = {
        "body": body,
        "key_id": KEY_ID,
        "signature": _sign_test_body(body),
    }
    intent_row = runtime.store.one(
        "SELECT payload FROM packets WHERE kind='ActionIntent' AND event_id=?",
        (pending["source_event_id"],),
    )
    intent = json.loads(intent_row["payload"])
    assert intent["producer_component"] == "C5_ANDROID_COMPANION"
    assert intent["action_id"] == action_id
    assert intent["action_type"] == "launch_app"
    assert intent["permission"] == "OPERATOR_TTY_AND_ANDROID_COMPANION_UI"

    other_session = runtime.store.new_session()
    other_event = runtime.store.event(other_session, "other session action")
    other_intent = packet(
        "ActionIntent", "C5_ANDROID_COMPANION", other_event["event_id"],
        other_event["brain_generation_id"], [other_event["source_ref"]],
        action_id="9" * 32, action_type="launch_app",
        permission="OPERATOR_TTY_AND_ANDROID_COMPANION_UI",
    )
    runtime.store.add_packet("ActionIntent", other_intent)

    before_restart = json.loads(controller.history())
    assert before_restart["session_scoped"] is True
    assert before_restart["count"] == 1
    assert before_restart["actions"][0]["action_id"] == action_id
    assert before_restart["actions"][0]["action_state"] == "DISPATCHED"
    assert "com.example.private_app" not in json.dumps(before_restart)
    assert "9" * 32 not in json.dumps(before_restart)

    controller.broker.close()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    after_restart = json.loads(controller.history())
    assert after_restart["actions"][0]["action_state"] == "DISPATCHED"

    receipt = json.loads(controller.poll(action_id))
    assert receipt["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert receipt["observed"] is False
    assert receipt["t8_authoritative"] is False
    assert receipt["world_learning_eligible"] is False

    history = json.loads(controller.history())
    item = history["actions"][0]
    assert item["action_id"] == action_id
    assert item["outcome_status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert item["observed"] is False
    assert item["evidence_level"] == "COMPANION_RECEIPT_ONLY"
    assert item["t8_authoritative"] is False
    assert item["world_learning_eligible"] is False
    assert "com.example.private_app" not in json.dumps(history)
    assert runtime.store.one("SELECT 1 FROM actions WHERE event_id=?", (pending["source_event_id"],)) is None

    # The ordinary local operator route exposes the read-only history; model-origin calls remain blocked.
    # A matching action_id alone must never join another event or elevate receipt authority.
    stored_outcome = runtime.store.one(
        "SELECT payload FROM packets WHERE kind='ActionOutcome' AND event_id=?",
        (pending["source_event_id"],),
    )
    valid_outcome = json.loads(stored_outcome["payload"])
    unrelated = runtime.store.event(runtime.session, "unrelated same-session event")
    forged_actual = {
        **valid_outcome["actual"],
        "observed": True,
        "t8_authoritative": True,
        "world_learning_eligible": True,
        "trusted_transition_eligible": True,
    }
    mismatched = packet(
        "ActionOutcome", "C5_ANDROID_COMPANION", unrelated["event_id"],
        unrelated["brain_generation_id"], [unrelated["source_ref"]],
        action_id=action_id, status="COMPANION_OUTCOME_UNKNOWN", actual=forged_actual,
    )
    runtime.store.add_packet("ActionOutcome", mismatched)
    authority_forgery = packet(
        "ActionOutcome", "C5_ANDROID_COMPANION", valid_outcome["event_id"],
        valid_outcome["brain_generation_id"], valid_outcome["provenance"],
        action_id=action_id, status="COMPANION_OUTCOME_UNKNOWN", actual=forged_actual,
    )
    runtime.store.add_packet("ActionOutcome", authority_forgery)
    with pytest.raises(ValueError, match="ANDROID_ACTION_OUTCOME_NOT_RECEIPT_ONLY"):
        jefbridge.controller(runtime).publish_android_action_outcome(
            authority_forgery["packet_id"], expected_session=runtime.session,
        )
    learning_forgery = packet(
        "ActionOutcome", "C5_ANDROID_COMPANION", valid_outcome["event_id"],
        valid_outcome["brain_generation_id"], valid_outcome["provenance"],
        action_id=action_id, status="COMPANION_OUTCOME_UNKNOWN",
        actual={
            **valid_outcome["actual"],
            "production_route": True,
            "training_authority": 1,
            "native_receiver_authority": 1,
        },
    )
    runtime.store.add_packet("ActionOutcome", learning_forgery)
    with pytest.raises(ValueError, match="ANDROID_ACTION_OUTCOME_NOT_RECEIPT_ONLY"):
        jefbridge.controller(runtime).publish_android_action_outcome(
            learning_forgery["packet_id"], expected_session=runtime.session,
        )
    auth_forgery = packet(
        "ActionOutcome", "C5_ANDROID_COMPANION", valid_outcome["event_id"],
        valid_outcome["brain_generation_id"], valid_outcome["provenance"],
        action_id=action_id, status="COMPANION_OUTCOME_UNKNOWN",
        actual={**valid_outcome["actual"], "auth_scheme": "UNSIGNED_OR_UNKNOWN"},
    )
    runtime.store.add_packet("ActionOutcome", auth_forgery)
    with pytest.raises(ValueError, match="ANDROID_ACTION_OUTCOME_NOT_RECEIPT_ONLY"):
        jefbridge.controller(runtime).publish_android_action_outcome(
            auth_forgery["packet_id"], expected_session=runtime.session,
        )
    after_forgery = json.loads(controller.history())
    assert after_forgery["actions"][0]["outcome_status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert after_forgery["actions"][0]["observed"] is False
    assert after_forgery["actions"][0]["t8_authoritative"] is False
    assert after_forgery["actions"][0]["world_learning_eligible"] is False

    tty_history = json.loads(_staged_operator(runtime).run(":android history"))
    assert tty_history["count"] == 1
    with pytest.raises(ValueError, match="lokale Operator-Eingaben"):
        _staged_operator(runtime).run(":android history", origin="MODEL")

    runtime._android_companion_controller.broker.close()
    controller.broker.close()
    runtime.store.close()


def test_unknown_companion_recovery_receipt_is_persisted_without_device_or_learning_authority(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "6" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    pending = json.loads(controller.launch("com.example.app", True))
    action_id = pending["action_id"]
    request = transport.submitted[-1]
    body = {
        **BODY,
        "action_id": action_id,
        "digest": request["digest"],
        "nonce": "8" * 32,
        "status": "OUTCOME_UNKNOWN",
        "local_consent": True,
    }
    transport.receipt = {
        "body": body,
        "key_id": KEY_ID,
        "signature": _sign_test_body(body),
    }

    recovered = json.loads(controller.poll(action_id))
    assert recovered["status"] == "COMPANION_OUTCOME_UNKNOWN"
    assert recovered["observed"] is False
    assert recovered["t8_authoritative"] is False
    assert recovered["world_learning_eligible"] is False
    assert recovered["receipt_status"] == "OUTCOME_UNKNOWN"

    row = runtime.store.one(
        "SELECT payload FROM packets WHERE kind='ActionOutcome' AND event_id=?",
        (pending["source_event_id"],),
    )
    outcome = json.loads(row["payload"])
    actual = outcome["actual"]
    assert outcome["status"] == "COMPANION_OUTCOME_UNKNOWN"
    assert actual["local_approval_evidence"] == "ANDROID_COMPANION_SIGNED_UI_CONFIRMATION"
    assert actual["observed"] is False
    assert actual["t8_authoritative"] is False
    assert actual["world_learning_eligible"] is False
    assert json.loads(controller.poll(action_id))["status"] == "ALREADY_FINAL"

    controller.broker.close()
    runtime.store.close()


def test_android_action_history_rejects_unbounded_or_non_integer_limits(tmp_path):
    runtime = make_runtime(tmp_path)
    controller = AndroidCompanionController(runtime, transport=FakeTransport())
    for invalid in (0, 51, True, 1.5, "5"):
        with pytest.raises(ValueError, match="history limit"):
            controller.history(invalid)
    controller.broker.close()
    runtime.store.close()



def _signed_receipt_for_request(
    transport, action_id, nonce, *, capability=None, os_permission_status=None
):
    request = transport.submitted[-1]
    body = {
        **BODY,
        "action_id": action_id,
        "digest": request["digest"],
        "nonce": nonce,
    }
    if capability is not None:
        body["capability"] = capability
    if os_permission_status is not None:
        body["os_permission_status"] = os_permission_status
    return {
        "body": body,
        "key_id": KEY_ID,
        "signature": _sign_test_body(body),
    }


def test_interactive_local_tty_requires_both_standard_descriptors(monkeypatch):
    monkeypatch.setattr(
        android_companion_runtime, "_is_interactive_local_tty", _ORIGINAL_INTERACTIVE_LOCAL_TTY
    )
    calls = []

    def isatty(fd):
        calls.append(fd)
        return True

    monkeypatch.setattr(android_companion_runtime.os, "isatty", isatty)
    assert android_companion_runtime._is_interactive_local_tty() is True
    assert calls == [0, 1]


@pytest.mark.parametrize(
    ("results", "expected_calls"),
    [
        ({0: False, 1: True}, [0]),
        ({0: True, 1: False}, [0, 1]),
    ],
)
def test_interactive_local_tty_rejects_each_non_tty_descriptor(monkeypatch, results, expected_calls):
    monkeypatch.setattr(
        android_companion_runtime, "_is_interactive_local_tty", _ORIGINAL_INTERACTIVE_LOCAL_TTY
    )
    calls = []

    def isatty(fd):
        calls.append(fd)
        return results[fd]

    monkeypatch.setattr(android_companion_runtime.os, "isatty", isatty)
    assert android_companion_runtime._is_interactive_local_tty() is False
    assert calls == expected_calls


@pytest.mark.parametrize("error_type", [OSError, ValueError])
def test_interactive_local_tty_fails_closed_on_descriptor_errors(monkeypatch, error_type):
    monkeypatch.setattr(
        android_companion_runtime, "_is_interactive_local_tty", _ORIGINAL_INTERACTIVE_LOCAL_TTY
    )

    def isatty(_fd):
        raise error_type("descriptor unavailable")

    monkeypatch.setattr(android_companion_runtime.os, "isatty", isatty)
    assert android_companion_runtime._is_interactive_local_tty() is False


def test_trust_and_android_actions_require_an_interactive_local_tty(tmp_path, monkeypatch):
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)

    monkeypatch.setattr(android_companion_runtime, "_is_interactive_local_tty", lambda: False)
    with pytest.raises(android_control.ControlDenied, match="interactive local Termux TTY"):
        controller.trust(KEY_ID, True)
    assert not controller.trust_path.exists()

    with pytest.raises(android_control.ControlDenied, match="interactive local Termux TTY"):
        controller.launch("com.example.app", True)
    with pytest.raises(android_control.ControlDenied, match="interactive local Termux TTY"):
        controller.open_url("https://example.com/", True)
    assert transport.submitted == []
    assert runtime.store.rows(
        "SELECT payload FROM packets WHERE kind='ActionIntent'", ()
    ) == []

    monkeypatch.setattr(android_companion_runtime, "_is_interactive_local_tty", lambda: True)
    controller.trust(KEY_ID, True)
    monkeypatch.setattr(android_companion_runtime, "_is_interactive_local_tty", lambda: False)
    with pytest.raises(android_control.ControlDenied, match="interactive local Termux TTY"):
        controller.launch("com.example.app", True)
    with pytest.raises(android_control.ControlDenied, match="interactive local Termux TTY"):
        controller.open_url("https://example.com/", True)
    assert transport.submitted == []
    assert runtime.store.rows(
        "SELECT payload FROM packets WHERE kind='ActionIntent'", ()
    ) == []

    controller.broker.close()
    runtime.store.close()


def test_open_url_is_consent_gated_source_bound_and_not_persisted_in_termux(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "8" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    url = "https://example.com/path?session_token=private"

    with pytest.raises(android_control.ControlDenied):
        controller.open_url("http://example.com", True)
    with pytest.raises(android_control.ControlDenied):
        controller.open_url(url, False)
    assert transport.submitted == []

    pending = json.loads(controller.open_url(url, True))
    assert pending["status"] == "PENDING_USER_APPROVAL"
    assert pending["action_type"] == "open_url"
    assert pending["url_host"] == "example.com"
    assert url not in json.dumps(pending)
    request = transport.submitted[0]
    assert request["capability"] == "open_url"
    assert request["args"] == {"url": url}
    assert request["companion_local_consent_required"] is True
    assert request["permission_bypass"] is False
    assert request["model_authority"] is False

    args_json = controller.broker.db.execute(
        "SELECT args_json FROM control_actions WHERE action_id=?",
        (pending["action_id"],),
    ).fetchone()[0]
    assert args_json is None
    event_row = runtime.store.one(
        "SELECT packet FROM events WHERE id=?", (pending["source_event_id"],)
    )
    event = json.loads(event_row["packet"])
    source_text = runtime.store.read_source(event["source_ref"])
    assert url not in str(source_text)
    assert "example.com" in str(source_text)

    transport.receipt = _signed_receipt_for_request(
        transport, pending["action_id"], "9" * 32,
        capability="open_url", os_permission_status="NOT_REQUIRED_FOR_OPEN_URL",
    )
    recorded = json.loads(controller.poll(pending["action_id"]))
    assert recorded["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recorded["observed"] is False
    assert recorded["t8_authoritative"] is False
    assert recorded["world_learning_eligible"] is False
    assert recorded["jef_space"]["status"] == "PUBLISHED"
    assert recorded["jef_space"]["representation"] == "SYMBOLIC_MESSAGE_SPACE_NOT_NATIVE_JEPA"
    assert recorded["jef_space"]["t8_authoritative"] is False
    assert recorded["jef_space"]["world_learning_eligible"] is False

    followup = runtime.store.event(runtime.session, "Did the browser open?")
    space = EnlightenedSpace(runtime.store, runtime.session)
    for receiver in ("B1_DETAIL", "B2_GIST", "C3_LANGUAGE"):
        view = space.consume(followup, receiver, query="Did the browser open?")
        action_messages = [item for item in view["messages"] if item["from"] == "C5_ACTION"]
        assert len(action_messages) == 1
        assert action_messages[0]["authority"] == "CONTROL_ONLY"
        assert "open_url receipt" in action_messages[0]["semantic_cue_not_fact"]

    actual = runtime.store.one(
        "SELECT payload FROM packets WHERE kind='ActionOutcome' "
        "AND json_extract(payload,'$.action_id')=?",
        (pending["action_id"],),
    )
    persisted = json.loads(actual["payload"])
    assert persisted["actual"]["capability"] == "open_url"
    assert persisted["actual"]["android_os_permission_status"] == "NOT_REQUIRED_FOR_OPEN_URL"
    assert persisted["actual"]["companion_user_approval"] is True
    assert persisted["actual"]["device_execution_claimed"] is False
    assert persisted["actual"]["production_route"] is False
    assert persisted["actual"]["training_authority"] == 0
    assert persisted["actual"]["native_receiver_authority"] == 0
    assert persisted["actual"]["trusted_transition_eligible"] is False
    assert url not in json.dumps(persisted)
    history = json.loads(controller.history())
    assert history["actions"][0]["action_type"] == "open_url"
    assert url not in json.dumps(history)
    controller.broker.close()
    runtime.store.close()


def test_open_url_receipt_recovers_after_restart_without_raw_url_or_redispatch(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "b" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    url = "https://example.com/private?token=never-store"

    pending = json.loads(controller.open_url(url, True))
    action_id = pending["action_id"]
    assert controller.broker.db.execute(
        "SELECT args_json FROM control_actions WHERE action_id=?", (action_id,)
    ).fetchone()[0] is None
    controller.broker.close()

    restarted = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    assert restarted.broker.dispatched[action_id].recovery_only is True
    transport.receipt = _signed_receipt_for_request(
        transport, action_id, "c" * 32,
        capability="open_url", os_permission_status="NOT_REQUIRED_FOR_OPEN_URL",
    )
    recovered = json.loads(restarted.poll(action_id))
    assert recovered["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recovered["jef_space"]["status"] == "PUBLISHED"
    assert len(transport.submitted) == 1
    assert restarted.broker.action_state(action_id) == "RECEIPT_VERIFIED"
    assert url not in json.dumps(restarted.history())
    assert url not in json.dumps(runtime.store.one(
        "SELECT payload FROM packets WHERE kind='ActionOutcome' AND json_extract(payload,'$.action_id')=?",
        (action_id,),
    ))
    restarted.broker.close()
    runtime.store.close()


def test_open_url_receipt_finalizes_from_store_after_broker_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "d" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.open_url("https://example.com/a?token=hidden", True))
    action_id = pending["action_id"]
    transport.receipt = _signed_receipt_for_request(
        transport, action_id, "e" * 32,
        capability="open_url", os_permission_status="NOT_REQUIRED_FOR_OPEN_URL",
    )
    original_record = controller.broker.record_companion_receipt

    def crash_after_store_commit(selected_action_id, digest, *, verified):
        if verified:
            raise OSError("simulated process death after Store commit")
        return original_record(selected_action_id, digest, verified=verified)

    monkeypatch.setattr(controller.broker, "record_companion_receipt", crash_after_store_commit)
    with pytest.raises(OSError, match="after Store commit"):
        controller.poll(action_id)
    assert controller.broker.action_state(action_id) == "RECEIPT_CONSUMED"
    assert runtime.store.one(
        "SELECT 1 FROM packets WHERE kind='ActionOutcome' AND json_extract(payload,'$.action_id')=?",
        (action_id,),
    ) is not None
    controller.broker.close()

    restarted = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    assert restarted.broker.consumed[action_id].recovery_only is True
    recovered = json.loads(restarted.poll(action_id))
    assert recovered["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recovered["recovered_from_store"] is True
    assert recovered["jef_space"]["status"] in {"PUBLISHED", "ALREADY_PRESENT"}
    assert len(transport.submitted) == 1
    assert restarted.broker.action_state(action_id) == "RECEIPT_VERIFIED"
    restarted.broker.close()
    runtime.store.close()


def test_operator_tty_routes_open_url_and_rejects_non_tty_origin(tmp_path):
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    runtime._android_companion_controller = controller

    with pytest.raises(ValueError, match="lokale Operator-Eingaben"):
        _staged_operator(runtime).run(
            ":android open-url https://example.com/path --confirm",
            origin="MODEL",
        )
    result = json.loads(_staged_operator(runtime).run(
        ":android open-url https://example.com/path --confirm"
    ))
    assert result["status"] == "PENDING_USER_APPROVAL"
    assert result["action_type"] == "open_url"
    assert result["url_host"] == "example.com"
    assert transport.submitted[0]["capability"] == "open_url"
    controller.broker.close()
    runtime.store.close()


def test_operator_android_help_includes_open_url(tmp_path):
    runtime = make_runtime(tmp_path)
    assert "open-url <https-url> --confirm" in _staged_operator(runtime).run(":android")


def test_claimed_receipt_retries_after_restart_without_redispatch(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "2" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.launch("com.example.app", True))
    action_id = pending["action_id"]
    transport.receipt = _signed_receipt_for_request(transport, action_id, "7" * 32)
    outcome_calls = []
    original_outcome = transport.outcome

    def counted_outcome(selected_action_id):
        outcome_calls.append(selected_action_id)
        return original_outcome(selected_action_id)

    transport.outcome = counted_outcome
    original_persist = android_outcomes.persist_companion_outcome

    def crash_before_store_commit(*args, **kwargs):
        raise OSError("simulated process death after receipt claim")

    monkeypatch.setattr(android_outcomes, "persist_companion_outcome", crash_before_store_commit)
    with pytest.raises(OSError, match="simulated process death"):
        controller.poll(action_id)
    assert controller.broker.action_state(action_id) == "RECEIPT_CONSUMED"
    assert runtime.store.one(
        "SELECT 1 FROM packets WHERE kind='ActionOutcome' AND json_extract(payload,'$.action_id')=?",
        (action_id,),
    ) is None
    assert len(outcome_calls) == 1
    controller.broker.close()

    monkeypatch.setattr(android_outcomes, "persist_companion_outcome", original_persist)
    restarted = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    recovered = json.loads(restarted.poll(action_id))
    assert recovered["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recovered["observed"] is False
    assert recovered["t8_authoritative"] is False
    assert recovered["world_learning_eligible"] is False
    assert len(outcome_calls) == 2
    assert len(transport.submitted) == 1
    assert restarted.broker.action_state(action_id) == "RECEIPT_VERIFIED"
    restarted.broker.close()
    runtime.store.close()


def test_committed_receipt_recovers_locally_after_broker_finalize_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "3" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.launch("com.example.app", True))
    action_id = pending["action_id"]
    transport.receipt = _signed_receipt_for_request(transport, action_id, "8" * 32)
    outcome_calls = []
    original_outcome = transport.outcome

    def counted_outcome(selected_action_id):
        outcome_calls.append(selected_action_id)
        return original_outcome(selected_action_id)

    transport.outcome = counted_outcome
    original_record = controller.broker.record_companion_receipt

    def crash_after_store_commit(selected_action_id, digest, *, verified):
        if verified:
            raise OSError("simulated process death after Store commit")
        return original_record(selected_action_id, digest, verified=verified)

    monkeypatch.setattr(controller.broker, "record_companion_receipt", crash_after_store_commit)
    with pytest.raises(OSError, match="after Store commit"):
        controller.poll(action_id)
    assert controller.broker.action_state(action_id) == "RECEIPT_CONSUMED"
    assert runtime.store.one(
        "SELECT 1 FROM packets WHERE kind='ActionOutcome' AND json_extract(payload,'$.action_id')=?",
        (action_id,),
    ) is not None
    assert len(outcome_calls) == 1
    controller.broker.close()

    restarted = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    recovered = json.loads(restarted.poll(action_id))
    assert recovered["status"] == "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED"
    assert recovered["recovered_from_store"] is True
    assert recovered["observed"] is False
    assert recovered["t8_authoritative"] is False
    assert recovered["world_learning_eligible"] is False
    assert len(outcome_calls) == 1
    assert len(transport.submitted) == 1
    assert restarted.broker.action_state(action_id) == "RECEIPT_VERIFIED"
    restarted.broker.close()
    runtime.store.close()


def test_committed_receipt_recovery_rejects_tampered_store_digest_without_remote_retry(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "4" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.launch("com.example.app", True))
    action_id = pending["action_id"]
    transport.receipt = _signed_receipt_for_request(transport, action_id, "9" * 32)
    outcome_calls = []
    original_outcome = transport.outcome

    def counted_outcome(selected_action_id):
        outcome_calls.append(selected_action_id)
        return original_outcome(selected_action_id)

    transport.outcome = counted_outcome
    original_record = controller.broker.record_companion_receipt

    def crash_after_store_commit(selected_action_id, digest, *, verified):
        if verified:
            raise OSError("simulated process death after Store commit")
        return original_record(selected_action_id, digest, verified=verified)

    monkeypatch.setattr(controller.broker, "record_companion_receipt", crash_after_store_commit)
    with pytest.raises(OSError, match="after Store commit"):
        controller.poll(action_id)
    controller.broker.close()

    with runtime.store.mutex:
        row = runtime.store.db.execute(
            "SELECT id,payload FROM packets WHERE kind='ActionOutcome' AND json_extract(payload,'$.action_id')=?",
            (action_id,),
        ).fetchone()
        assert row is not None
        payload = json.loads(row["payload"])
        payload["actual"]["digest"] = "f" * 64
        runtime.store.db.execute(
            "UPDATE packets SET payload=? WHERE id=?",
            (json.dumps(payload, sort_keys=True), row["id"]),
        )

    restarted = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    with pytest.raises(android_control.ControlDenied, match="receipt-only authority checks"):
        restarted.poll(action_id)
    assert restarted.broker.action_state(action_id) == "RECEIPT_CONSUMED"
    assert len(outcome_calls) == 1
    assert len(transport.submitted) == 1
    restarted.broker.close()
    runtime.store.close()

def test_action_intent_persistence_failure_cancels_before_dispatch(tmp_path, monkeypatch):
    monkeypatch.setattr(android_control.secrets, "token_hex", lambda size: "5" * (size * 2))
    runtime = make_runtime(tmp_path)
    transport = FakeTransport()
    controller = AndroidCompanionController(runtime, transport=transport, clock=lambda: 1000.0)
    controller.trust(KEY_ID, True)

    original_add_packet = runtime.store.add_packet

    def fail_intent_persistence(kind, value):
        if kind == "ActionIntent":
            raise OSError("intent persistence unavailable")
        return original_add_packet(kind, value)

    monkeypatch.setattr(runtime.store, "add_packet", fail_intent_persistence)
    try:
        with pytest.raises(OSError, match="intent persistence unavailable"):
            controller.launch("com.example.app", True)

        action_id = "5" * 32
        assert controller.broker.action_state(action_id) == "CANCELLED"
        assert transport.submitted == []
        assert runtime.store.one(
            "SELECT 1 FROM packets WHERE kind='ActionIntent' AND json_extract(payload,'$.action_id')=?",
            (action_id,),
        ) is None
    finally:
        controller.broker.close()
        runtime.store.close()


def test_capability_registry_accepts_exact_media_projection_one_shot_contract(tmp_path):
    raw = capability_snapshot(screen_capture_ready=True)
    registry = CapabilityRegistry.parse(raw)
    capture = registry.require_ready("screen_capture")
    assert capture.status == "READY_WITH_PER_SESSION_OS_CONSENT"
    assert capture.provider == "MEDIA_PROJECTION_ONE_SHOT"
    assert capture.per_action_consent is True
    assert capture.android_os_permission_required is True
    assert capture.result_observed is True
    assert capture.learning_authority is False

    runtime = make_runtime(tmp_path)
    controller = AndroidCompanionController(
        runtime, transport=FakeTransport(capability_override=raw)
    )
    assert json.loads(controller.capabilities()) == raw
    controller.broker.close()
    runtime.store.close()


@pytest.mark.parametrize(
    "enabled,paired,expected_status",
    [
        (False, True, "OFF_STOP_SWITCH"),
        (True, False, "OFF_TERMUX_NOT_PAIRED"),
        (False, False, "OFF_TERMUX_NOT_PAIRED"),
    ],
)
def test_screen_capture_registry_preserves_stop_and_pairing_state(
    enabled, paired, expected_status
):
    raw = capability_snapshot(
        enabled=enabled, paired=paired, screen_capture_ready=True
    )
    registry = CapabilityRegistry.parse(raw)
    assert registry.capability("screen_capture").status == expected_status
    with pytest.raises(CapabilityRegistryError):
        registry.require_ready("screen_capture")


@pytest.mark.parametrize(
    "mutation",
    [
        lambda value: value["capabilities"][4].update(
            status="READY_WITH_PER_ACTION_CONSENT"
        ),
        lambda value: value["capabilities"][4].update(
            provider="PACKAGE_MANAGER_LAUNCH_INTENT"
        ),
        lambda value: value["capabilities"][4].update(per_action_consent=False),
        lambda value: value["capabilities"][4].update(
            android_os_permission_required=False
        ),
        lambda value: value["capabilities"][4].update(result_observed=False),
        lambda value: value["capabilities"][4].update(learning_authority=True),
    ],
)
def test_screen_capture_registry_rejects_wrong_provider_or_escalated_contract(mutation):
    raw = capability_snapshot(screen_capture_ready=True)
    mutation(raw)
    with pytest.raises(CapabilityRegistryError):
        CapabilityRegistry.parse(raw)


def test_launch_app_remains_available_when_one_shot_screen_capture_is_advertised(
    tmp_path, monkeypatch
):
    raw = capability_snapshot(screen_capture_ready=True)
    runtime = make_runtime(tmp_path)
    transport = FakeTransport(capability_override=raw)
    controller = AndroidCompanionController(
        runtime, transport=transport, clock=lambda: 1000.0
    )
    controller.trust(KEY_ID, True)
    pending = json.loads(controller.launch("com.example.app", True))
    assert pending["status"] == "PENDING_USER_APPROVAL"
    assert len(transport.submitted) == 1
    assert transport.submitted[0]["capability"] == "launch_app"
    controller.broker.close()
    runtime.store.close()
