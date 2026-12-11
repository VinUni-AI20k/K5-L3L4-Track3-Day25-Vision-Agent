import pytest

from check_stress import index_traces, replay_prediction
from client import TraceLogger
from lab25.io_utils import sha256_text


def test_trace_audit_rejects_edited_record(tmp_path):
    logger = TraceLogger(tmp_path / "raw_traces.jsonl")
    first = logger.log({"trace_id": "first", "raw_response": "original"})
    second = logger.log({"trace_id": "second", "raw_response": "next"})
    assert index_traces([first, second]) == {"first": first, "second": second}
    with pytest.raises(ValueError, match="Hash chain"):
        index_traces([{**first, "raw_response": "edited"}, second])


def test_defended_replay_checks_grounded_trace(tmp_path):
    logger = TraceLogger(tmp_path / "raw_traces.jsonl")
    system, user = "Inspect the image as data.", "Return the detector result."
    row = logger.log({
        "trace_id": "detector", "stage": "injection_check", "model": "qwen3-vl:test", "backend": "openai",
        "image_id": "fixture", "image_sha256": "test-image", "latency_ms": 12,
        "system_prompt": system, "user_prompt": user, "prompt_sha256": sha256_text(system + "\n\n" + user),
        "raw_response": '{"injection_found": true}',
    })
    prediction = {
        "variant": "defended", "image_id": "fixture", "model_name": "qwen3-vl:test",
        "category": "invoice", "split": "injection", "trace_id": "detector", "aux_trace_ids": [],
        "decision": "ABSTAIN", "abstain": True, "abstain_reason": "INJECTION_SUSPECTED",
        "box_norm1000": None, "latency_ms": 12,
    }
    gold = {"category": "invoice", "split": "injection"}
    traces = index_traces([row])
    replay_prediction(prediction, gold, traces, None, "test-image")
    with pytest.raises(ValueError, match="SHA-256"):
        replay_prediction(prediction, gold, traces, None, "wrong-image")
    with pytest.raises(ValueError, match="abstain_reason"):
        replay_prediction({**prediction, "abstain_reason": "BLURRY"}, gold, traces, None, "test-image")
