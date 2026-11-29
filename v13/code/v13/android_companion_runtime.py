"""Android companion orchestration.

Action proposals remain operator-TTY-only. A normal Runtime turn may consume
only a user-created, one-shot MediaProjection frame after the companion is
explicitly enabled/paired and the signed per-session OS-consent receipt is
verified. This path grants no Android action or learning authority.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path

from .android_control import AndroidControlBroker, ControlDenied
from .android_capabilities import CapabilityRegistry, CapabilityRegistryError
from .android_companion_transport import AndroidCompanionTransport, CompanionTransportError
from .android_companion_ecdsa import ECDSAReceiptVerifier
from .android_outcomes import accept_and_persist_companion_receipt
from .contracts import packet
from .common import atomic_write, dumps
from .android_url import UnsafeAndroidUrl, https_host, validate_https_url


def _is_interactive_local_tty():
    try:
        return os.isatty(0) is True and os.isatty(1) is True
    except (OSError, ValueError):
        return False


def _require_local_tty():
    if not _is_interactive_local_tty():
        raise ControlDenied(
            "Android companion trust and actions require an interactive local Termux TTY"
        )


_HELP = (
    ":android status|capabilities|pair|trust <key-id> --confirm|"
    "launch <package> --confirm|open-url <https-url> --confirm|"
    "poll <action-id>|cancel <action-id>|pending|history [1..50]|frame-status|stop"
)


class AndroidCompanionController:
    def __init__(self, runtime, *, transport=None, clock=None):
        self.runtime = runtime
        self.home = Path(runtime.home)
        self.db_dir = self.home / "data" / "db"
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.clock = clock or time.time
        self.transport = transport or AndroidCompanionTransport()
        self.broker = AndroidControlBroker(self.db_dir / "android_control.sqlite", clock=self.clock)
        self.trust_path = self.db_dir / "android_companion_trust.json"
        self.verifier_path = self.db_dir / "android_companion_receipts.sqlite"
        self.ui_frame_verifier_path = self.db_dir / "android_companion_ui_frame_receipts.sqlite"

    def _provider_key(self):
        info = self.transport.public_key()
        if (info.get("schema") != "v14.android-companion-public-key/1"
                or info.get("algorithm") != "ECDSA_P256_SHA256"
                or type(info.get("key_id")) is not str
                or not re.fullmatch(r"[0-9a-f]{64}", info["key_id"])
                or type(info.get("public_key_sec1_base64")) is not str):
            raise ControlDenied("companion public key unavailable or malformed")
        try:
            point = base64.b64decode(info["public_key_sec1_base64"], validate=True)
        except Exception as exc:
            raise ControlDenied("companion public key encoding invalid") from exc
        if len(point) != 65 or point[0] != 4:
            raise ControlDenied("companion public key is not P-256 SEC1")
        if hashlib.sha256(point).hexdigest() != info["key_id"]:
            raise ControlDenied("companion public-key fingerprint mismatch")
        return info, point

    def _pinned_key(self):
        try:
            trust = json.loads(self.trust_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ControlDenied("public key not pinned; run :android pair then :android trust <key-id> --confirm") from exc
        if trust.get("schema") != "v14.android-companion-trust/1":
            raise ControlDenied("invalid companion trust record")
        info, point = self._provider_key()
        if (trust.get("key_id") != info["key_id"]
                or trust.get("public_key_sec1_base64") != info["public_key_sec1_base64"]):
            raise ControlDenied("companion key changed; explicit re-pairing required")
        return trust, point, info

    def status(self):
        trust = None
        try:
            trust = json.loads(self.trust_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        return dumps({
            "status": "LOCAL_COMPANION_CONTROLLER",
            "broker_stopped": self.broker.stopped,
            "pinned_key_id": trust.get("key_id") if trust else None,
            "pending_local": len(self.broker.pending),
            "approved_local": len(self.broker.approved),
            "dispatched_local": len(self.broker.dispatched) + len(self.broker.consumed),
            "android_device_verified": False,
            "redmi_status": "REDMI_UNVERIFIED",
        })

    def frame_status(self):
        """Read verified one-shot frame metadata without consuming bytes or nonce."""
        trust, public_key, _ = self._pinned_key()
        from .android_companion_ui_frames import (
            AndroidCompanionFrameProvider, ECDSAUIFrameReceiptVerifier,
        )
        verifier = ECDSAUIFrameReceiptVerifier(
            self.ui_frame_verifier_path, public_key, trust["key_id"], clock=self.clock,
        )
        provider = AndroidCompanionFrameProvider(self.transport, verifier)
        try:
            return dumps(provider.status())
        finally:
            provider.close()

    @contextmanager
    def open_current_turn(self, runtime=None):
        """Yield a one-shot frame grant only when a live OS-consented frame exists."""
        trust, public_key, _ = self._pinned_key()
        from .android_companion_ui_frames import (
            AndroidCompanionFrameProvider, ECDSAUIFrameReceiptVerifier,
        )
        verifier = ECDSAUIFrameReceiptVerifier(
            self.ui_frame_verifier_path, public_key, trust["key_id"], clock=self.clock,
        )
        provider = AndroidCompanionFrameProvider(self.transport, verifier)
        provider_closed = False
        try:
            status = provider.status()
            if status.get("status") != "FRAME_READY":
                # Close the one-shot verifier/provider before yielding an empty
                # lease; the caller may keep the context open for the whole turn.
                provider_closed = True
                provider.close()
                yield None
                return
            with provider.open_current_turn(runtime or self.runtime) as grant:
                yield grant
        finally:
            if not provider_closed:
                provider.close()

    def _capability_registry(self):
        return CapabilityRegistry.parse(self.transport.capabilities())

    def capabilities(self):
        try:
            return dumps(self._capability_registry().to_dict())
        except CapabilityRegistryError as exc:
            # The operator can inspect a bounded failure, but callers never
            # receive a partially trusted capability list.
            return dumps({
                "status": "INVALID_CAPABILITY_REGISTRY",
                "fail_closed": True,
                "reason": str(exc)[:240],
            })

    def pair(self):
        info, _ = self._provider_key()
        return dumps({
            "status": "COMPARE_BEFORE_TRUST",
            "key_id": info["key_id"],
            "key_storage_status": info.get("key_storage_status", "UNVERIFIED"),
            "instruction": "Compare key_id with the fingerprint shown inside the companion app; then type :android trust <key-id> --confirm.",
            "key_auto_trusted": False,
        })

    def trust(self, fingerprint, confirm):
        _require_local_tty()
        if confirm is not True:
            raise ControlDenied("explicit :android trust <key-id> --confirm required")
        if type(fingerprint) is not str or not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
            raise ControlDenied("invalid key fingerprint")
        info, _ = self._provider_key()
        if fingerprint != info["key_id"]:
            raise ControlDenied("fingerprint does not match the paired companion")
        trust = {
            "schema": "v14.android-companion-trust/1",
            "key_id": info["key_id"],
            "public_key_sec1_base64": info["public_key_sec1_base64"],
            "key_storage_status": info.get("key_storage_status", "UNVERIFIED"),
            "trusted_at": int(self.clock()),
            "trust_source": "EXPLICIT_LOCAL_OPERATOR_FINGERPRINT",
        }
        atomic_write(self.trust_path, json.dumps(trust, sort_keys=True, separators=(",", ":")))
        return dumps({"status": "PINNED", "key_id": info["key_id"], "automatic_trust": False})

    def _submit_action(self, capability, args, target_label, confirm, *, command, result_key):
        _require_local_tty()
        self.runtime.require_idle()
        if confirm is not True:
            raise ControlDenied(f"explicit :android {command} --confirm required")
        self._pinned_key()
        try:
            self._capability_registry().require_ready(capability)
        except CapabilityRegistryError as exc:
            raise ControlDenied(str(exc)) from exc
        self.broker.start()
        session = self.runtime.session or self.runtime.store.new_session()
        # Keep sensitive URL path/query out of Store source text and audit rows.
        event = self.runtime.store.event(
            session, "Operator requested " + capability + " target=" + target_label
        )
        proposal = self.broker.propose(
            capability, args, ttl=30,
            event_id=event["event_id"], source_ref=event["source_ref"],
        )
        try:
            intent = packet(
                "ActionIntent", "C5_ANDROID_COMPANION", event["event_id"],
                event["brain_generation_id"], [event["source_ref"]],
                action_id=proposal.action_id, action_type=capability,
                permission="OPERATOR_TTY_AND_ANDROID_COMPANION_UI",
            )
            self.runtime.store.add_packet("ActionIntent", intent)
        except Exception:
            self.broker.cancel(proposal.action_id)
            raise
        self.broker.approve(proposal.action_id, confirmed_by_local_ui=True)
        envelope = self.broker.dispatch_approved(proposal.action_id)
        try:
            response = self.transport.submit(envelope)
            if (response.get("status") != "PENDING_USER_APPROVAL"
                    or response.get("action_id") != proposal.action_id):
                raise ControlDenied("companion did not acknowledge the exact action id")
        except Exception as submit_exc:
            try:
                remote_cancel = self.transport.cancel(proposal.action_id)
            except Exception as cancel_exc:
                remote_cancel = {"status": "UNAVAILABLE", "error": type(cancel_exc).__name__}
            if (remote_cancel.get("status") == "CANCELLED"
                    and remote_cancel.get("action_id") == proposal.action_id):
                self.broker.cancel(proposal.action_id)
                raise
            self.broker.mark_submit_uncertain(proposal.action_id)
            result = {
                "status": "SUBMIT_UNCERTAIN", "action_id": proposal.action_id,
                "action_type": capability, "target": target_label,
                "submit_error": type(submit_exc).__name__,
                "companion_cancel": remote_cancel,
                "next": ":android poll " + proposal.action_id,
            }
            result[result_key] = target_label
            return dumps(result)
        result = {
            "status": "PENDING_USER_APPROVAL", "action_id": proposal.action_id,
            "action_type": capability, "target": target_label,
            "source_event_id": event["event_id"],
            "companion_approval_required": True, "device_execution_claimed": False,
            "next": ":android poll " + proposal.action_id,
        }
        result[result_key] = target_label
        return dumps(result)

    def launch(self, package, confirm):
        if (type(package) is not str or len(package) > 180
                or not re.fullmatch(r"[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+", package)):
            raise ControlDenied("invalid Android package name")
        return self._submit_action(
            "launch_app", {"package": package}, package, confirm,
            command="launch <package>", result_key="package",
        )

    def open_url(self, url, confirm):
        try:
            validate_https_url(url)
            host = https_host(url)
        except UnsafeAndroidUrl as exc:
            raise ControlDenied(str(exc)) from exc
        return self._submit_action(
            "open_url", {"url": url}, host, confirm,
            command="open-url <https-url>", result_key="url_host",
        )

    def _stored_receipt_outcome(self, action_id):
        """Validate a previously committed receipt so a crash cannot force a remote retry."""
        proposal = self.broker.consumed.get(action_id)
        if proposal is None:
            raise ControlDenied("receipt-consumed action has no recoverable local proposal")
        intent_rows = self.runtime.store.rows(
            "SELECT p.payload,p.event_id AS packet_event_id,e.packet AS event_packet,e.session_id "
            "FROM packets p JOIN events e ON e.id=p.event_id "
            "WHERE p.kind='ActionIntent' AND json_extract(p.payload,'$.action_id')=?",
            (action_id,),
        )
        outcome_rows = self.runtime.store.rows(
            "SELECT p.payload,p.event_id AS packet_event_id,e.packet AS event_packet,e.session_id "
            "FROM packets p JOIN events e ON e.id=p.event_id "
            "WHERE p.kind='ActionOutcome' AND json_extract(p.payload,'$.action_id')=?",
            (action_id,),
        )
        if not outcome_rows:
            return None
        if len(intent_rows) != 1 or len(outcome_rows) != 1:
            raise ControlDenied("stored receipt recovery has ambiguous intent/outcome records")
        intent_row, outcome_row = intent_rows[0], outcome_rows[0]
        if (intent_row["session_id"] != self.runtime.session
                or outcome_row["session_id"] != self.runtime.session):
            raise ControlDenied("stored receipt recovery crossed the active session")
        try:
            intent = json.loads(intent_row["payload"])
            event = json.loads(intent_row["event_packet"])
            outcome = json.loads(outcome_row["payload"])
            outcome_event = json.loads(outcome_row["event_packet"])
        except (TypeError, ValueError) as exc:
            raise ControlDenied("stored receipt recovery record is malformed") from exc
        if (not isinstance(intent, dict) or not isinstance(event, dict)
                or not isinstance(outcome, dict) or not isinstance(outcome_event, dict)):
            raise ControlDenied("stored receipt recovery record has an invalid packet shape")
        event_id = intent_row["packet_event_id"]
        generation_id = event.get("brain_generation_id")
        source_ref = event.get("source_ref")
        if (not isinstance(source_ref, dict)
                or not isinstance(source_ref.get("source_id"), str)
                or not source_ref["source_id"]
                or event != outcome_event
                or outcome_row["packet_event_id"] != event_id
                or event.get("event_id") != event_id
                or not isinstance(generation_id, str)
                or proposal.event_id != event_id
                or proposal.source_ref != source_ref
                or proposal.capability not in {"launch_app", "open_url"}):
            raise ControlDenied("stored receipt recovery source/event binding changed")
        if (intent.get("producer_component") != "C5_ANDROID_COMPANION"
                or intent.get("event_id") != event_id
                or intent.get("brain_generation_id") != generation_id
                or intent.get("provenance") != [source_ref]
                or intent.get("action_id") != action_id
                or intent.get("action_type") != proposal.capability
                or intent.get("permission") != "OPERATOR_TTY_AND_ANDROID_COMPANION_UI"):
            raise ControlDenied("stored receipt recovery intent binding changed")
        actual = outcome.get("actual") if isinstance(outcome, dict) else None
        status_map = {
            "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED": (
                "DISPATCHED_UNVERIFIED", True, "ANDROID_COMPANION_SIGNED_UI_CONFIRMATION"
            ),
            "COMPANION_USER_DENIED": (
                "USER_DENIED", False, "ANDROID_COMPANION_USER_DENIAL"
            ),
            "COMPANION_DISPATCH_FAILED": (
                "FAILED_TO_DISPATCH", True, "ANDROID_COMPANION_SIGNED_UI_CONFIRMATION"
            ),
            "COMPANION_OUTCOME_UNKNOWN": (
                "OUTCOME_UNKNOWN", True, "ANDROID_COMPANION_SIGNED_UI_CONFIRMATION"
            ),
        }
        expected = status_map.get(outcome.get("status")) if isinstance(outcome, dict) else None
        if (outcome.get("producer_component") != "C5_ANDROID_COMPANION"
                or outcome.get("action_id") != action_id
                or outcome.get("event_id") != event_id
                or outcome.get("brain_generation_id") != generation_id
                or outcome.get("provenance") != [source_ref]
                or expected is None
                or not isinstance(actual, dict)
                or actual.get("outcome_kind") != "ANDROID_COMPANION_RECEIPT"
                or actual.get("capability") != proposal.capability
                or type(actual.get("digest")) is not str
                or re.fullmatch(r"[0-9a-f]{64}", actual["digest"]) is None
                or actual["digest"] != proposal.digest
                or type(actual.get("receipt_nonce")) is not str
                or re.fullmatch(r"[0-9a-f]{32}", actual["receipt_nonce"]) is None
                or actual.get("receipt_schema") != "v14.android-companion-receipt/1"
                or actual.get("auth_scheme") != "ECDSA_P256_SHA256_ANDROID_KEYSTORE"
                or actual.get("android_os_permission_status") != {
                    "launch_app": "NOT_REQUIRED_FOR_LAUNCH_APP",
                    "open_url": "NOT_REQUIRED_FOR_OPEN_URL",
                }.get(proposal.capability)
                or actual.get("key_storage_status") not in {
                    "ANDROID_KEYSTORE_SOFTWARE_BACKED", "ANDROID_KEYSTORE_HARDWARE_BACKED"
                }
                or actual.get("receipt_status") != expected[0]
                or actual.get("companion_local_consent_claim") is not expected[1]
                or actual.get("companion_user_approval") is not expected[1]
                or actual.get("local_approval_evidence") != expected[2]
                or actual.get("device_execution_claimed") is not False
                or actual.get("production_route") is not False
                or actual.get("training_authority") != 0
                or actual.get("native_receiver_authority") != 0
                or actual.get("observed") is not False
                or actual.get("evidence_level") != "COMPANION_RECEIPT_ONLY"
                or actual.get("t8_authoritative") is not False
                or actual.get("world_learning_eligible") is not False
                or actual.get("trusted_transition_eligible") is not False):
            raise ControlDenied("stored receipt recovery failed its receipt-only authority checks")
        return outcome

    def _publish_jef_action_outcome(self, packet_id):
        """Best-effort idempotent C5 -> JEF -> shared-space receipt bridge."""
        try:
            from . import jefbridge
            return jefbridge.controller(self.runtime).publish_android_action_outcome(
                packet_id, expected_session=self.runtime.session,
            )
        except Exception as exc:
            # The signed ActionOutcome is already durable; a later :android poll
            # can retry this symbolic publication without redispatching the action.
            return {"status": "UNAVAILABLE", "error": type(exc).__name__}

    def poll(self, action_id):
        self.runtime.require_idle()
        if type(action_id) is not str or re.fullmatch(r"[0-9a-f]{32}", action_id) is None:
            raise ControlDenied("invalid action identifier")
        state = self.broker.action_state(action_id)
        if state == "RECEIPT_CONSUMED":
            stored = self._stored_receipt_outcome(action_id)
            if stored is not None:
                actual = stored["actual"]
                self.broker.start()
                self.broker.record_companion_receipt(
                    action_id, actual["digest"], verified=True
                )
                return dumps({
                    "status": stored["status"],
                    "packet_id": stored["packet_id"],
                    "observed": actual["observed"],
                    "t8_authoritative": actual["t8_authoritative"],
                    "world_learning_eligible": actual["world_learning_eligible"],
                    "receipt_status": actual["receipt_status"],
                    "jef_space": self._publish_jef_action_outcome(stored["packet_id"]),
                    "recovered_from_store": True,
                })
        if state in {"RECEIPT_VERIFIED", "RECEIPT_REJECTED", "CANCELLED", "EXPIRED", "DROPPED_ON_RESTART"}:
            result = {"status": "ALREADY_FINAL", "action_id": action_id, "action_state": state}
            if state == "RECEIPT_VERIFIED":
                row = self.runtime.store.one(
                    "SELECT id FROM packets WHERE kind='ActionOutcome' "
                    "AND json_extract(payload,'$.action_id')=? ORDER BY rowid DESC LIMIT 1",
                    (action_id,),
                )
                if row is not None:
                    result["jef_space"] = self._publish_jef_action_outcome(row["id"])
            return dumps(result)
        trust, public_key, _ = self._pinned_key()
        self.broker.start()
        response = self.transport.outcome(action_id)
        if response.get("status") != "READY":
            if state == "SUBMIT_UNCERTAIN":
                return dumps({
                    "status": "SUBMIT_UNCERTAIN",
                    "action_id": action_id,
                    "companion_status": response.get("status", "UNKNOWN"),
                    "next": ":android cancel " + action_id + " after checking the companion",
                })
            return dumps(response)
        receipt = response.get("receipt")
        verifier = ECDSAReceiptVerifier(
            self.verifier_path, public_key, trust["key_id"], clock=self.clock
        )
        verifier.start()
        try:
            outcome, packet = accept_and_persist_companion_receipt(
                self.runtime.store, self.broker, verifier, action_id, receipt
            )
        finally:
            verifier.close()
        return dumps({
            "status": outcome.status,
            "packet_id": packet["packet_id"],
            "observed": outcome.observed,
            "t8_authoritative": outcome.details.get("t8_authoritative", False),
            "world_learning_eligible": outcome.details.get("world_learning_eligible", False),
            "receipt_status": outcome.details.get("receipt_status"),
            "jef_space": self._publish_jef_action_outcome(packet["packet_id"]),
        })

    def cancel(self, action_id):
        state = self.broker.action_state(action_id)
        if state == "RECEIPT_CONSUMED":
            return dumps({
                "status": "RECEIPT_PENDING_STORE",
                "action_id": action_id,
                "next": "retry :android poll; the signed receipt has already been consumed",
            })
        if state in {"DISPATCHED", "SUBMIT_UNCERTAIN"}:
            try:
                remote = self.transport.cancel(action_id)
            except Exception as exc:
                remote = {"status": "UNAVAILABLE", "error": type(exc).__name__}
            if (remote.get("status") == "CANCELLED"
                    and remote.get("action_id") == action_id):
                local = self.broker.cancel(action_id)
                return dumps({"status": "CANCELLED", "local_cancelled": local, "companion": remote})
            self.broker.mark_submit_uncertain(action_id)
            return dumps({"status": "SUBMIT_UNCERTAIN", "action_id": action_id,
                          "local_cancelled": False, "companion": remote})
        local = self.broker.cancel(action_id)
        return dumps({"status": "CANCELLED_LOCAL_ONLY", "local_cancelled": local,
                      "companion": "NOT_DISPATCHED"})

    def pending(self):
        return dumps(self.transport.pending())

    def history(self, limit=20):
        """Read-only current-session C5 journal with exact event/source joins."""
        if type(limit) is not int or isinstance(limit, bool) or not 1 <= limit <= 50:
            raise ValueError("history limit must be an integer from 1 to 50")
        session = self.runtime.session
        if not session:
            return dumps({"status": "OK", "session_scoped": True, "count": 0, "actions": []})
        intent_rows = self.runtime.store.rows(
            "SELECT p.payload,p.created,p.event_id AS packet_event_id,e.packet AS event_packet "
            "FROM packets p JOIN events e ON e.id=p.event_id "
            "WHERE p.kind='ActionIntent' AND e.session_id=? ORDER BY p.rowid DESC LIMIT ?",
            (session, limit),
        )
        outcome_rows = self.runtime.store.rows(
            "SELECT p.payload,p.created,p.event_id AS packet_event_id,e.packet AS event_packet "
            "FROM packets p JOIN events e ON e.id=p.event_id "
            "WHERE p.kind='ActionOutcome' AND e.session_id=? ORDER BY p.rowid DESC LIMIT ?",
            (session, limit * 4),
        )
        actions = {}
        bindings = {}
        for row in intent_rows:
            try:
                value = json.loads(row["payload"])
                event = json.loads(row["event_packet"])
            except (TypeError, ValueError):
                continue
            if value.get("producer_component") != "C5_ANDROID_COMPANION":
                continue
            action_id = value.get("action_id")
            if (type(action_id) is not str or len(action_id) != 32
                    or any(ch not in "0123456789abcdef" for ch in action_id)):
                continue
            event_id = row["packet_event_id"]
            generation_id = event.get("brain_generation_id")
            source_ref = event.get("source_ref")
            provenance = value.get("provenance")
            if (type(event_id) is not str or type(generation_id) is not str
                    or value.get("event_id") != event_id
                    or value.get("brain_generation_id") != generation_id
                    or event.get("event_id") != event_id
                    or event.get("brain_generation_id") != generation_id
                    or not isinstance(source_ref, dict)
                    or not isinstance(source_ref.get("source_id"), str)
                    or provenance != [source_ref]
                    or value.get("action_type") not in {"launch_app", "open_url"}
                    or value.get("permission") != "OPERATOR_TTY_AND_ANDROID_COMPANION_UI"
                    or action_id in actions):
                continue
            try:
                action_state = self.broker.action_state(action_id)
            except Exception:
                action_state = None
            bindings[action_id] = {
                "event_id": event_id,
                "brain_generation_id": generation_id,
                "source_ref": source_ref,
                "provenance": provenance,
                "action_type": value["action_type"],
            }
            actions[action_id] = {
                "action_id": action_id,
                "event_id": event_id,
                "action_type": value["action_type"],
                "permission": value["permission"],
                "action_state": action_state or "UNKNOWN",
                "outcome_status": None,
                "observed": False,
                "evidence_level": "NO_COMPANION_RECEIPT",
                "t8_authoritative": False,
                "world_learning_eligible": False,
                "created": row["created"],
            }
        allowed_statuses = {
            "COMPANION_ATTESTED_NOT_DEVICE_VERIFIED",
            "COMPANION_USER_DENIED",
            "COMPANION_DISPATCH_FAILED",
            "COMPANION_OUTCOME_UNKNOWN",
        }
        for row in outcome_rows:
            try:
                value = json.loads(row["payload"])
                event = json.loads(row["event_packet"])
            except (TypeError, ValueError):
                continue
            actual = value.get("actual")
            if (value.get("producer_component") != "C5_ANDROID_COMPANION"
                    or not isinstance(actual, dict)
                    or actual.get("outcome_kind") != "ANDROID_COMPANION_RECEIPT"
                    or actual.get("observed") is not False
                    or actual.get("evidence_level") != "COMPANION_RECEIPT_ONLY"
                    or actual.get("t8_authoritative") is not False
                    or actual.get("world_learning_eligible") is not False
                    or actual.get("trusted_transition_eligible") is not False
                    or value.get("status") not in allowed_statuses
                    or type(value.get("action_id")) is not str):
                continue
            action_id = value["action_id"]
            entry = actions.get(action_id)
            binding = bindings.get(action_id)
            if entry is None or binding is None:
                continue
            event_id = row["packet_event_id"]
            generation_id = event.get("brain_generation_id")
            if (value.get("event_id") != event_id
                    or value.get("brain_generation_id") != generation_id
                    or event.get("event_id") != event_id
                    or event.get("brain_generation_id") != generation_id
                    or event_id != binding["event_id"]
                    or generation_id != binding["brain_generation_id"]
                    or event.get("source_ref") != binding["source_ref"]
                    or value.get("provenance") != binding["provenance"]
                    or value.get("provenance") != [event.get("source_ref")]
                    or actual.get("capability") != binding["action_type"]):
                continue
            entry.update(
                outcome_status=value["status"],
                observed=False,
                evidence_level="COMPANION_RECEIPT_ONLY",
                t8_authoritative=False,
                world_learning_eligible=False,
            )
        ordered = sorted(actions.values(), key=lambda item: item.get("created", 0), reverse=True)[:limit]
        return dumps({
            "status": "OK",
            "session_scoped": True,
            "count": len(ordered),
            "actions": ordered,
            "claim_limit": "Companion receipts attest dispatch/consent only; they are not device observation or T8 learning evidence.",
        })

    def close(self):
        """Close only local controller resources; never issue remote device actions."""
        self.broker.close()
        close = getattr(self.transport, "close", None)
        if callable(close):
            close()

    def stop(self):
        remote = {"status": "UNAVAILABLE"}
        try:
            pending_response = self.transport.pending()
            if pending_response.get("status") != "OK":
                remote = {"status": "UNAVAILABLE", "reason": "PENDING_STATUS_UNCONFIRMED"}
            else:
                results = []
                for item in pending_response.get("pending", []):
                    action_id = item.get("action_id")
                    if type(action_id) is not str or re.fullmatch(r"[0-9a-f]{32}", action_id) is None:
                        continue
                    try:
                        result = self.transport.cancel(action_id)
                    except Exception as exc:
                        result = {"status": "UNAVAILABLE", "error": type(exc).__name__}
                    results.append(result)
                    if (result.get("status") == "CANCELLED"
                            and result.get("action_id") == action_id):
                        try:
                            self.broker.cancel(action_id)
                        except ControlDenied:
                            pass
                    else:
                        try:
                            self.broker.mark_submit_uncertain(action_id)
                        except ControlDenied:
                            pass
                remote = {"status": "CANCEL_ATTEMPTED", "results": results}
        except Exception as exc:
            remote = {"status": "UNAVAILABLE", "reason": type(exc).__name__}
        self.broker.stop()
        uncertain = sorted(
            action_id for action_id in self.broker.dispatched
            if self.broker.action_state(action_id) == "SUBMIT_UNCERTAIN"
        )
        return dumps({
            "status": "LOCAL_BROKER_STOPPED",
            "companion_cancellations": remote,
            "uncertain_action_ids": uncertain,
            "companion_app_stop_switch": "separate; open the Android companion UI if needed",
        })


def _controller(runtime):
    current = getattr(runtime, "_android_companion_controller", None)
    if current is None:
        current = AndroidCompanionController(runtime)
        runtime._android_companion_controller = current
    return current


def operator_command(runtime, args):
    if not args or args[0] == "help":
        return _HELP
    command = args[0].lower()
    controller = _controller(runtime)
    if command == "status" and len(args) == 1:
        return controller.status()
    if command == "capabilities" and len(args) == 1:
        return controller.capabilities()
    if command == "pair" and len(args) == 1:
        return controller.pair()
    if command == "trust" and len(args) == 3 and args[2] == "--confirm":
        return controller.trust(args[1], True)
    if command == "launch" and len(args) == 3 and args[2] == "--confirm":
        return controller.launch(args[1], True)
    if command == "open-url" and len(args) == 3 and args[2] == "--confirm":
        return controller.open_url(args[1], True)
    if command == "poll" and len(args) == 2:
        return controller.poll(args[1])
    if command == "cancel" and len(args) == 2:
        return controller.cancel(args[1])
    if command == "pending" and len(args) == 1:
        return controller.pending()
    if command == "frame-status" and len(args) == 1:
        return controller.frame_status()
    if command == "history" and len(args) in (1, 2):
        try:
            limit = int(args[1]) if len(args) == 2 else 20
        except (TypeError, ValueError, OverflowError):
            raise ValueError(_HELP) from None
        return controller.history(limit)
    if command == "stop" and len(args) == 1:
        return controller.stop()
    raise ValueError(_HELP)
