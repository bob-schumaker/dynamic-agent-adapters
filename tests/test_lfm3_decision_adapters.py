from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import UTC, datetime
from threading import Event

import pytest

from dynamic_agent_runner import (
    ModelAdapterBinding,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelCapabilityProfile,
    ModelDecisionQuestion,
    ModelDecisionRequest,
    ModelInputPart,
)
from dynamic_agent_adapters.lfm3.decision import LFM3DecisionAdapter, map_d1_answers
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile


IDENTITY = get_lfm3_profile("d1-2b").descriptor.identity


def _request(kinds: frozenset[str], *, options: tuple = ()) -> ModelDecisionRequest:
    return ModelDecisionRequest(
        IDENTITY,
        (ModelInputPart("state", "text", text='{"answer":"café"}'),),
        (ModelDecisionQuestion("q", "question", options, kinds),),
        mode="typed_answers",
    )


def _host_adapter(profile, runtime):
    return LFM3DecisionAdapter(
        profile,
        runtime,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        calibration_digest=profile.descriptor.materials[0].digest,
    )


def test_noul_maps_probability_semantics() -> None:
    answer = map_d1_answers(_request(frozenset({"probability"})), {"answers": {"q": {"type": "noul", "noul": .7}}}).answers[0]
    assert answer.kind == "probability"
    assert answer.measure.kind == "calibrated_probability"
    assert answer.measure.value == .7
    assert answer.measure.calibration_basis.digest == get_lfm3_profile("d1-2b").descriptor.materials[0].digest


def test_text_span_is_unicode_codepoint_range_bound_to_unique_part() -> None:
    answer = map_d1_answers(
        _request(frozenset({"text_extraction"})),
        {"answers": {"q": {"type": "text", "text": "café", "span": [10, 14], "found": .9}}},
    ).answers[0]
    assert answer.evidence[0].part_id == "state"
    assert (answer.evidence[0].start, answer.evidence[0].end) == (10, 14)


def test_rejects_ambiguous_text_source_and_bad_probability() -> None:
    request = _request(frozenset({"text_extraction"}))
    request = ModelDecisionRequest(
        IDENTITY,
        request.input_parts + (ModelInputPart("state2", "text", text="other"),),
        request.questions,
        mode=request.mode,
    )
    with pytest.raises(ValueError, match="ambiguous"):
        map_d1_answers(request, {"answers": {"q": {"type": "text", "text": "x", "span": [0, 1], "found": 1}}})
    with pytest.raises(ValueError, match="probability"):
        map_d1_answers(_request(frozenset({"probability"})), {"answers": {"q": {"type": "noul", "noul": 1.2}}})


def test_d1_omni_rejects_video_inputs() -> None:
    from dynamic_agent_runner import ModelMediaInputReference

    media = ModelMediaInputReference(
        reference_id="video", modality="video", media_type="video/mp4",
        digest="a" * 64, size_bytes=1, duration_ms=1000,
    )
    request = ModelDecisionRequest(
        get_lfm3_profile("d1-omni-2b").descriptor.identity,
        (ModelInputPart("video", "media", media=media),),
        (ModelDecisionQuestion("q", "question", (), frozenset({"probability"})),),
        mode="typed_answers",
    )
    with pytest.raises(ValueError, match="does not accept video"):
        map_d1_answers(request, {"answers": {"q": {"type": "noul", "noul": .5}}}, model="d1-Omni-2B")


def test_decision_mapper_rejects_unrepresented_input_combinations():
    from dynamic_agent_runner import ModelMediaInputReference

    profile = get_lfm3_profile("d1-2b")
    audio = ModelMediaInputReference(
        "audio", "audio", "audio/wav", 1, "b" * 64, duration_ms=1000,
    )
    request = ModelDecisionRequest(
        profile.descriptor.identity,
        (
            ModelInputPart("state", "text", text="state"),
            ModelInputPart("audio", "media", media=audio),
        ),
        (ModelDecisionQuestion("q", "question", (), frozenset({"probability"})),),
        mode="typed_answers",
    )
    with pytest.raises(ValueError, match="capability"):
        map_d1_answers(request, {"answers": {"q": {"type": "noul", "noul": .5}}})


def test_omni_noul_uses_omni_calibration_material() -> None:
    request = ModelDecisionRequest(
        get_lfm3_profile("d1-omni-2b").descriptor.identity,
        (ModelInputPart("state", "text", text="state"),),
        (ModelDecisionQuestion("q", "question", (), frozenset({"probability"})),),
        mode="typed_answers",
    )
    answer = map_d1_answers(
        request, {"answers": {"q": {"type": "noul", "noul": .3}}},
        model="d1-Omni-2B",
    ).answers[0]
    assert answer.measure.calibration_basis.digest == "182270f679ee9b8ead5d2d3f37ea5f297839126baaced22e4cd57d48cfaf1772"


@pytest.mark.parametrize(
    ("kinds", "raw_type", "raw", "expected"),
    [
        (frozenset({"abstention"}), "abstention", {}, "abstention"),
        (frozenset({"date_extraction"}), "date", {"date": None, "text": "tomorrow", "found": .8}, "date_extraction"),
        (frozenset({"numeric_estimate"}), "number", {"number": 5, "unit": "widgets", "interval": [3, 7]}, "numeric_estimate"),
    ],
)
def test_nullable_and_typed_extraction_answer_families(kinds, raw_type, raw, expected) -> None:
    request = _request(kinds)
    # The absent date is retained as parse failure because the source found a value.
    answer = map_d1_answers(request, {"answers": {"q": {"type": raw_type, **raw}}}).answers[0]
    assert answer.kind == expected
    if expected == "date_extraction":
        assert answer.parse_state == "parse_failed"
        assert answer.raw_text == "tomorrow"
    if expected == "numeric_estimate":
        assert answer.value == 5
        assert (answer.interval.lower, answer.interval.upper) == (3, 7)


def test_choice_and_independent_multiple_choice_keep_probability_semantics() -> None:
    options = (("a", "A"), ("b", "B"))
    choice = map_d1_answers(
        _request(frozenset({"choice", "score_vector"}), options=options),
        {"answers": {"q": {"type": "choice", "choice": "a", "confidence": .8, "probabilities": {"a": .8, "b": .2}}}},
    ).answers[0]
    assert choice.kind == "score_vector"
    assert choice.score_semantics == "calibrated_probability"
    assert choice.calibration_basis.digest == get_lfm3_profile("d1-2b").descriptor.materials[0].digest
    selection = map_d1_answers(
        _request(frozenset({"choice", "option_selection"}), options=options),
        {"answers": {"q": {"type": "choice", "choices": ["a"], "probabilities": {"a": .7, "b": .2}}}},
    ).answers[0]
    assert selection.kind == "option_selection"
    assert selection.probability_semantics == "independent"
    assert [item.value for item in selection.probabilities] == [.7, .2]
    with pytest.raises(ValueError, match="greatest-probability"):
        map_d1_answers(
            _request(frozenset({"choice", "score_vector"}), options=options),
            {"answers": {"q": {"type": "choice", "choice": "b", "confidence": .8, "probabilities": {"a": .8, "b": .2}}}},
        )
    with pytest.raises(ValueError, match="tie cannot be represented"):
        map_d1_answers(
            _request(frozenset({"choice", "score_vector"}), options=options),
            {"answers": {"q": {"type": "choice", "choice": "a", "confidence": .5, "probabilities": {"a": .5, "b": .5}}}},
        )


def test_score_keeps_ordinal_distribution_and_units_are_required_for_numbers() -> None:
    score = map_d1_answers(
        _request(frozenset({"ordinal_rating"})),
        {"answers": {"q": {"type": "score", "score": 1, "confidence": .6, "probabilities": {"0": .2, "1": .6, "2": .2}}}},
    ).answers[0]
    assert score.kind == "ordinal_rating"
    assert score.readout == "median"
    assert [item.value for item in score.distribution] == [.2, .6, .2]
    with pytest.raises(ValueError, match="unit"):
        map_d1_answers(
            _request(frozenset({"numeric_estimate"})),
            {"answers": {"q": {"type": "number", "number": 3}}},
        )


def test_extraction_states_keep_missing_and_parse_failure_distinct() -> None:
    date_missing = map_d1_answers(
        _request(frozenset({"date_extraction"})),
        {"answers": {"q": {"type": "date", "date": None, "text": None, "found": .1}}},
    ).answers[0]
    date_parse_failure = map_d1_answers(
        _request(frozenset({"date_extraction"})),
        {"answers": {"q": {"type": "date", "date": None, "text": "someday", "found": .9}}},
    ).answers[0]
    numeric_missing = map_d1_answers(
        _request(frozenset({"numeric_estimate"})),
        {"answers": {"q": {"type": "number", "number": None, "unit": "widgets", "found": .2}}},
    ).answers[0]
    assert date_missing.parse_state == numeric_missing.parse_state == "missing"
    assert date_parse_failure.parse_state == "parse_failed"
    assert date_parse_failure.raw_text == "someday"


def test_spatial_mapping_preserves_boxes_count_lower_bound_presence_and_measures() -> None:
    from dynamic_agent_runner import ModelMediaInputReference

    image = ModelMediaInputReference(
        reference_id="image", modality="image", media_type="image/png",
        digest="b" * 64, size_bytes=10, pixel_count=16,
    )
    request = ModelDecisionRequest(
        IDENTITY,
        (ModelInputPart("state", "text", text="state"), ModelInputPart("image", "media", media=image)),
        (ModelDecisionQuestion("q", "question", (), frozenset({"spatial"})),),
        mode="typed_answers",
    )
    answer = map_d1_answers(
        request,
        {"answers": {"q": {"type": "boxes", "boxes": [
            {"box": {"left": .1, "top": .2, "right": .4, "bottom": .6}, "found": .8, "confidence": .7},
        ], "count": 1, "at_least": True, "presence": [.9, .3]}}},
    ).answers[0]
    assert answer.count == 1 and answer.at_least is True
    assert answer.count_probabilities[1].option_id == "k=2"
    assert answer.count_probabilities[1].value == .3
    region = answer.regions[0]
    assert region.presence.kind == "calibrated_probability" and region.presence.value == .8
    assert region.presence.calibration_basis.digest == get_lfm3_profile("d1-2b").descriptor.materials[0].digest
    assert region.localization_confidence.kind == "confidence"
    assert region.box.part_id == "image"
    assert (region.box.x, region.box.y, region.box.width, region.box.height) == pytest.approx((.1, .2, .3, .4))


def test_malformed_spatial_and_out_of_range_numeric_values_reject() -> None:
    from dynamic_agent_runner import ModelMediaInputReference

    image = ModelMediaInputReference(
        reference_id="image", modality="image", media_type="image/png",
        digest="b" * 64, size_bytes=10, pixel_count=16,
    )
    request = ModelDecisionRequest(
        IDENTITY,
        (ModelInputPart("state", "text", text="state"), ModelInputPart("image", "media", media=image)),
        (ModelDecisionQuestion("q", "question", (), frozenset({"spatial"})),),
        mode="typed_answers",
    )
    with pytest.raises(ValueError, match="bounds"):
        map_d1_answers(request, {"answers": {"q": {"type": "box", "box": {"left": .8, "top": .2, "right": .4, "bottom": .6}, "found": .7, "confidence": .5}}})
    ranged = ModelDecisionRequest(
        IDENTITY,
        (ModelInputPart("state", "text", text="value"),),
        (ModelDecisionQuestion("q", "question", (), frozenset({"numeric_estimate"}), units=("widgets",), bounds=(0, 10)),),
        mode="typed_answers",
    )
    with pytest.raises(ValueError, match="bounds"):
        map_d1_answers(ranged, {"answers": {"q": {"type": "number", "number": 11, "unit": "widgets"}}})
    with pytest.raises(ValueError, match="outside source"):
        map_d1_answers(_request(frozenset({"text_extraction"})), {"answers": {"q": {"type": "text", "text": "x", "span": [0, 99], "found": .9}}})


def test_multi_question_results_keep_exact_request_order_and_cardinality() -> None:
    request = ModelDecisionRequest(
        IDENTITY,
        (ModelInputPart("state", "text", text="state"),),
        (
            ModelDecisionQuestion("first", "first?", (), frozenset({"probability"})),
            ModelDecisionQuestion("second", "second?", (), frozenset({"abstention"})),
        ),
        mode="typed_answers",
    )
    result = map_d1_answers(
        request,
        {"answers": {
            "second": {"type": "abstention"},
            "first": {"type": "noul", "noul": .4},
        }},
    )
    assert result.question_ids == ("first", "second")
    assert tuple(answer.question_id for answer in result.answers) == result.question_ids
    with pytest.raises(ValueError, match="incomplete"):
        map_d1_answers(request, {"answers": {"first": {"type": "noul", "noul": .4}}})


def test_unavailable_d1_adapter_fails_in_dar_facade_before_host_dispatch() -> None:
    profile = get_lfm3_profile("d1-2b")
    limits = ModelAdapterLimits(
        max_input_bytes=2048, max_input_parts=2, max_result_bytes=2048,
        max_decision_questions=2, max_options_per_question=2,
    )
    variant = replace(profile.descriptor.profile.variants[0], limits=limits)
    descriptor = replace(
        profile.descriptor,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.descriptor.profile.permitted_uses,
            variants=(variant,),
        ),
    )

    class HostRuntime:
        calls = 0

        def decide(self, request, *, context):
            self.calls += 1
            raise AssertionError("unavailable runtime must not be called")

    runtime = HostRuntime()
    adapter = _host_adapter(profile, runtime)
    request = ModelDecisionRequest(
        profile.descriptor.identity,
        (ModelInputPart("state", "text", text="state"),),
        (ModelDecisionQuestion("q", "question", (), frozenset({"probability"})),),
        mode="typed_answers",
    )
    with pytest.raises(ModelAdapterExecutionError):
        asyncio.run(ModelAdapterExecutionFacade().execute_decision(
            ModelAdapterBinding(descriptor=descriptor, adapter=adapter), request,
            issuer_id="host", invocation_id="d1", now=datetime(2026, 12, 1, tzinfo=UTC),
            cancellation=Event(),
        ))
    assert runtime.calls == 0


def test_d1_qualification_path_maps_host_answer_without_changing_availability():
    profile = get_lfm3_profile("d1-2b")
    was_available = profile.available

    class HostRuntime:
        def decide(self, request, *, context):
            return {"answers": {"q": {"type": "noul", "noul": 0.7}}}

    class Context:
        def raise_if_cancelled(self):
            return None

    adapter = _host_adapter(profile, HostRuntime())
    result = adapter._decide_profile_call(
        _request(frozenset({"probability"})), context=Context()
    )

    assert profile.available is was_available
    assert result.answers[0].kind == "probability"
    assert result.answers[0].measure.value == 0.7
    assert (
        result.answers[0].measure.calibration_basis.digest
        == profile.descriptor.materials[0].digest
    )


@pytest.mark.parametrize(
    ("field", "wrong"),
    [
        ("model_id", "wrong-model"),
        ("revision", "wrong-revision"),
        ("runtime_id", "wrong-runtime"),
        ("processor_model_id", "wrong-processor"),
        ("processor_revision", "wrong-processor-revision"),
        ("calibration_digest", "0" * 64),
    ],
)
def test_host_identity_mismatch_is_rejected_without_runtime_calls(field, wrong) -> None:
    profile = get_lfm3_profile("d1-2b")
    identity = {
        "model_id": profile.model_id,
        "revision": profile.revision,
        "runtime_id": profile.runtime_candidate,
        "processor_model_id": profile.model_id,
        "processor_revision": profile.revision,
        "calibration_digest": profile.descriptor.materials[0].digest,
    }
    identity[field] = wrong

    class HostRuntime:
        calls = 0

        def decide(self, request, *, context):
            self.calls += 1

    runtime = HostRuntime()
    with pytest.raises(ValueError, match="identity"):
        LFM3DecisionAdapter(profile, runtime, **identity)
    assert runtime.calls == 0
