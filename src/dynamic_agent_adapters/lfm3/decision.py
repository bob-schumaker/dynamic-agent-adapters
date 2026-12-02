"""Map caller-provided d1 prediction results to DAR typed answers.

This module deliberately contains no model/runtime imports; the host owns model
loading and invocation. Answer kinds without a calibration binding field retain
the profile's pinned calibration basis as provenance, but cannot repeat it on
each returned scalar. This includes independent selection probabilities,
extraction found probabilities, ordinal distributions/confidence, and spatial
count/localization measures. Bindable `noul`, exclusive score vectors, and
spatial presence measures carry the profile material identity directly.
"""

from __future__ import annotations

import math
import inspect
from collections.abc import Mapping
from typing import Any

from dynamic_agent_runner import (
    ModelAbstentionAnswer, ModelDateExtractionAnswer,
    ModelDecisionMeasure, ModelDecisionRequest, ModelDecisionResult,
    ModelImageRegionEvidence, ModelNumericEstimateAnswer, ModelNumericInterval,
    ModelMaterialIdentity, ModelModality, ModelOperation, ModelOptionScore,
    ModelOptionSelectionAnswer, ModelOrdinalRatingAnswer, ModelProbabilityAnswer,
    ModelScoreVectorAnswer, ModelSpatialAnswer,
    ModelSpatialRegion, ModelTextExtractionAnswer, ModelTextSpanEvidence,
    validate_model_capability_request,
    validate_model_decision_result,
)
from dynamic_agent_adapters.lfm3.profiles import (
    LFM3Profile,
    get_lfm3_profile,
    require_available_profile,
)


def map_d1_answers(
    request: ModelDecisionRequest, raw: object, *, model: str = "d1-2B"
) -> ModelDecisionResult:
    """Map fake or host raw answers, preserving typed semantics where representable."""
    if model not in {"d1-2B", "d1-Omni-2B"}:
        raise ValueError("unsupported d1 model")
    profile = get_lfm3_profile("d1-2b" if model == "d1-2B" else "d1-omni-2b")
    if request.identity != profile.descriptor.identity:
        raise ValueError("d1 request identity does not match its profile")
    calibration = _calibration_material(profile.descriptor.materials)
    if not isinstance(raw, Mapping) or not isinstance(raw.get("answers"), Mapping):
        raise ValueError("d1 answers are malformed")
    raw_answers = raw["answers"]
    if set(raw_answers) != set(request.question_ids):
        raise ValueError("d1 answers are incomplete")
    if model == "d1-Omni-2B" and any(
        part.kind == "media" and part.media.modality.value == "video"
        for part in request.input_parts
    ):
        raise ValueError("d1-Omni-2B does not accept video")
    _validate_capability(profile, request)
    text_parts = tuple(p for p in request.input_parts if p.kind in {"text", "json"})
    image_parts = tuple(
        p for p in request.input_parts
        if p.kind == "media" and p.media.modality.value == "image"
    )
    answers = tuple(
        _map_one(q, raw_answers[q.question_id], text_parts, image_parts, calibration)
        for q in request.questions
    )
    result = ModelDecisionResult(request.identity, request.question_ids, answers)
    validate_model_decision_result(request, result, profile.descriptor)
    return result


class LFM3DecisionAdapter:
    """Decision protocol adapter around a caller-owned, host-bound runtime."""

    def __init__(
        self,
        profile: LFM3Profile,
        runtime: object,
        *,
        model_id: str,
        revision: str,
        runtime_id: str,
        processor_model_id: str,
        processor_revision: str,
        calibration_digest: str,
    ) -> None:
        if profile.profile_id not in {"d1-2b", "d1-omni-2b"}:
            raise ValueError("profile is not a d1 decision profile")
        if get_lfm3_profile(profile.profile_id) is not profile:
            raise ValueError("d1 profile is not canonical")
        expected_calibration = _calibration_material(profile.descriptor.materials).digest
        if (model_id, revision, runtime_id, processor_model_id,
            processor_revision, calibration_digest) != (
                profile.model_id, profile.revision, profile.runtime_candidate,
                profile.model_id, profile.revision, expected_calibration,
            ):
            raise ValueError("d1 host runtime identity does not match its profile")
        self.identity = profile.descriptor.identity
        self._profile = profile
        self.model_id = model_id
        self.revision = revision
        self.runtime_id = runtime_id
        self.processor_model_id = processor_model_id
        self.processor_revision = processor_revision
        self.calibration_digest = calibration_digest
        self._runtime = runtime
        self._model = "d1-2B" if profile.profile_id == "d1-2b" else "d1-Omni-2B"

    def decide(self, request: ModelDecisionRequest, *, context: object):
        if not isinstance(request, ModelDecisionRequest) or request.identity != self.identity:
            raise ValueError("d1 request identity mismatch")
        runtime = require_available_profile(
            self._profile, self._runtime,
            model_id=self._profile.model_id,
            revision=self._profile.revision,
            runtime_id=self._profile.runtime_candidate,
        )
        return self._decide_profile_call(request, context=context, runtime=runtime)

    def _decide_profile_call(
        self,
        request: ModelDecisionRequest,
        *,
        context: object,
        runtime: object | None = None,
    ):
        """Exercise host-to-DAR translation without opening profile admission."""
        if not isinstance(request, ModelDecisionRequest) or request.identity != self.identity:
            raise ValueError("d1 request identity mismatch")
        _validate_capability(self._profile, request)
        _check_cancelled(context)
        # Public ``decide`` checks profile availability before reaching this
        # host-binding path. Qualification probes may call it directly.
        host_runtime = self._runtime if runtime is None else runtime
        raw = host_runtime.decide(request, context=context)
        if inspect.isawaitable(raw):
            async def map_result():
                resolved = await raw
                _check_cancelled(context)
                return map_d1_answers(request, resolved, model=self._model)
            return map_result()
        _check_cancelled(context)
        return map_d1_answers(request, raw, model=self._model)


def _validate_capability(profile: LFM3Profile, request: ModelDecisionRequest) -> None:
    modalities = frozenset(
        ModelModality(part.kind) if part.kind in {"text", "json"}
        else part.media.modality
        for part in request.input_parts
    )
    variant = validate_model_capability_request(
        profile.descriptor,
        operation=ModelOperation.DECISION,
        input_modalities=modalities,
        output_mode=request.mode,
    )
    if any(not question.answer_kinds <= variant.answer_kinds for question in request.questions):
        raise ValueError("d1 decision answer kinds exceed profile capability")


def _check_cancelled(context: object) -> None:
    check = getattr(context, "raise_if_cancelled", None)
    if not callable(check):
        raise ValueError("d1 execution context cannot check cancellation")
    check()


def _map_one(  # noqa: C901
    q: Any, value: object, text_parts: tuple, image_parts: tuple,
    calibration: ModelMaterialIdentity,
) -> Any:
    if not isinstance(value, Mapping) or not isinstance(value.get("type"), str):
        raise ValueError("d1 answer is malformed")
    kind = value["type"]
    allowed = q.answer_kinds
    ids = tuple(option_id for option_id, _ in q.options)
    if kind == "abstention" and "abstention" in allowed:
        return ModelAbstentionAnswer(q.question_id)
    if kind == "noul" and "probability" in allowed:
        return ModelProbabilityAnswer(q.question_id, ModelDecisionMeasure(
            "calibrated_probability", _prob(value.get("noul")),
            calibration_id=calibration.digest, calibration_basis=calibration,
        ))
    if kind == "choice" and "choice" in allowed:
        if "choices" in value:
            probs = value.get("probabilities")
            _exact_keys(probs, ids)
            selected = tuple(option for option in ids if _prob(probs[option]) >= .5)
            if tuple(value["choices"]) != selected:
                raise ValueError("d1 multiple choice disagrees with probabilities")
            if not selected:
                raise ValueError("d1 multiple choice selected no declared option")
            return ModelOptionSelectionAnswer(q.question_id, selected, tuple(ModelOptionScore(i, _prob(probs[i])) for i in ids), "independent")
        choice = value.get("choice")
        if choice not in ids:
            raise ValueError("d1 choice is undeclared")
        probs = value.get("probabilities")
        _exact_keys(probs, ids)
        scores = tuple(ModelOptionScore(i, _prob(probs[i])) for i in ids)
        if not math.isclose(sum(s.value for s in scores), 1.0, abs_tol=1e-6):
            raise ValueError("d1 choice probabilities are not normalized")
        if _prob(value.get("confidence")) != max(score.value for score in scores):
            raise ValueError("d1 choice confidence disagrees with probabilities")
        if sum(score.value == max(item.value for item in scores) for score in scores) != 1:
            raise ValueError("d1 choice tie cannot be represented losslessly")
        if next(score.value for score in scores if score.option_id == choice) != max(score.value for score in scores):
            raise ValueError("d1 choice is not the greatest-probability option")
        return ModelScoreVectorAnswer(
            q.question_id, scores, "calibrated_probability",
            calibration_id=calibration.digest, calibration_basis=calibration,
        )
    if kind == "score" and "ordinal_rating" in allowed:
        probs = value.get("probabilities")
        if not isinstance(probs, Mapping) or not probs:
            raise ValueError("d1 ordinal distribution is malformed")
        level_ids = tuple(str(i) for i in range(len(probs)))
        _exact_keys(probs, level_ids)
        legend = value.get("legend", {})
        if legend and (not isinstance(legend, Mapping) or set(legend) != set(level_ids)):
            raise ValueError("d1 ordinal legend is malformed")
        levels = tuple(legend.get(i, i) for i in level_ids) if isinstance(legend, Mapping) else level_ids
        dist = tuple(ModelOptionScore(levels[index], _prob(probs[level_id])) for index, level_id in enumerate(level_ids))
        if not math.isclose(sum(s.value for s in dist), 1, abs_tol=1e-6):
            raise ValueError("d1 ordinal distribution is not normalized")
        if _prob(value.get("confidence")) != max(item.value for item in dist):
            raise ValueError("d1 ordinal confidence disagrees with distribution")
        score = _finite(value.get("score"))
        if not 0 <= score <= len(levels)-1:
            raise ValueError("d1 ordinal score is out of range")
        return ModelOrdinalRatingAnswer(q.question_id, score, levels, "median", dist, ModelDecisionMeasure("confidence", _prob(value.get("confidence"))))
    if kind == "text" and "text_extraction" in allowed:
        evidence, path = _text_evidence(value, text_parts)
        return ModelTextExtractionAnswer(q.question_id, value.get("text"), _optional_prob(value.get("found")), evidence, path)
    if kind == "date" and "date_extraction" in allowed:
        evidence, _ = _text_evidence(value, text_parts)
        parsed = value.get("date")
        state = _extraction_state(parsed, value.get("found"))
        return ModelDateExtractionAnswer(q.question_id, parsed, value.get("text"), _optional_prob(value.get("found")), state, evidence)
    if kind == "number" and "numeric_estimate" in allowed:
        evidence, _ = _text_evidence(value, text_parts, optional=True)
        unit = value.get("unit") or (q.units[0] if len(q.units) == 1 else None)
        if not unit:
            raise ValueError("d1 numeric unit is unresolved")
        if q.units and unit not in q.units:
            raise ValueError("d1 numeric unit is undeclared")
        number = value.get("number")
        interval = None
        if "interval" in value:
            pair = value["interval"]
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError("d1 numeric interval is malformed")
            interval = ModelNumericInterval("central_quantiles", _finite(pair[0]), _finite(pair[1]), .1, .9)
        state = _extraction_state(number, value.get("found"))
        if number is not None and q.bounds is not None and not q.bounds[0] <= _finite(number) <= q.bounds[1]:
            raise ValueError("d1 numeric value is outside declared bounds")
        return ModelNumericEstimateAnswer(q.question_id, None if number is None else _finite(number), unit, state, value.get("text"), _optional_prob(value.get("found")), interval, evidence)
    if kind in {"box", "boxes"} and "spatial" in allowed:
        if len(image_parts) != 1:
            raise ValueError("d1 spatial answer requires exactly one image")
        entries = [value] if kind == "box" else value.get("boxes")
        if not isinstance(entries, (list, tuple)):
            raise ValueError("d1 boxes are malformed")
        regions = tuple(_region(i, item, image_parts[0].part_id, calibration) for i, item in enumerate(entries))
        pres = value.get("presence", ()) if kind == "boxes" else ()
        if not isinstance(pres, (tuple, list)):
            raise ValueError("d1 box presence values are malformed")
        at_least = value.get("at_least", False)
        if not isinstance(at_least, bool):
            raise ValueError("d1 box count lower-bound marker is invalid")
        return ModelSpatialAnswer(q.question_id, regions, value.get("count"), at_least, tuple(ModelOptionScore(f"k={i+1}", _prob(p)) for i, p in enumerate(pres)))
    raise ValueError("d1 answer kind is unsupported for this question")


def _region(index: int, value: object, part_id: str,
            calibration: ModelMaterialIdentity) -> ModelSpatialRegion:
    if not isinstance(value, Mapping):
        raise ValueError("d1 box is malformed")
    box = value.get("box")
    ev = None
    if box is not None:
        if not isinstance(box, Mapping):
            raise ValueError("d1 box coordinates are malformed")
        left, right = _finite(box.get("left")), _finite(box.get("right"))
        top, bottom = _finite(box.get("top")), _finite(box.get("bottom"))
        ev = ModelImageRegionEvidence(part_id, left, top, right-left, bottom-top)
    return ModelSpatialRegion(
        str(index), ev,
        _measure(value.get("found"), "calibrated_probability", calibration),
        _measure(value.get("confidence"), "confidence", calibration),
    )


def _text_evidence(raw: Mapping, parts: tuple, optional: bool = False) -> tuple[tuple, str | None]:
    span = raw.get("span")
    if span is None:
        if optional:
            return (), None
        return (), None
    if not isinstance(span, (tuple, list)) or len(span) != 2 or len(parts) != 1:
        raise ValueError("d1 text span has ambiguous source part")
    part = parts[0]
    text = part.text if part.kind == "text" else part.rendered_text
    if text is None or not (0 <= span[0] < span[1] <= len(text)):
        raise ValueError("d1 text span is outside source")
    return (ModelTextSpanEvidence(part.part_id, span[0], span[1], raw.get("path")),), raw.get("path")


def _exact_keys(value: object, keys: tuple[str, ...]) -> None:
    if not isinstance(value, Mapping) or set(value) != set(keys):
        raise ValueError("d1 option probabilities do not match declared options")


def _finite(value: object) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError("d1 numeric value is invalid")
    return float(value)


def _prob(value: object) -> float:
    result = _finite(value)
    if not 0 <= result <= 1:
        raise ValueError("d1 probability is invalid")
    return result


def _optional_prob(value: object) -> float | None:
    return None if value is None else _prob(value)


def _extraction_state(value: object, found: object) -> str:
    if value is not None:
        return "parsed"
    return "missing" if found is not None and _prob(found) < .5 else "parse_failed"


def _measure(value: object, kind: str,
             calibration: ModelMaterialIdentity) -> ModelDecisionMeasure | None:
    if value is None:
        return None
    if kind == "calibrated_probability":
        return ModelDecisionMeasure(kind, _prob(value), calibration.digest, calibration)
    return ModelDecisionMeasure(kind, _prob(value))


def _calibration_material(materials: tuple) -> ModelMaterialIdentity:
    matches = tuple(item for item in materials if item.role == "calibration")
    if len(matches) != 1 or not isinstance(matches[0], ModelMaterialIdentity):
        raise ValueError("d1 calibration material identity is unavailable")
    return matches[0]
