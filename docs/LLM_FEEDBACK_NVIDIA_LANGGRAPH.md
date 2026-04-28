# NVIDIA + LangGraph Feedback Plan

## Goal

Add personalized coaching feedback without changing the current computer-vision core.

Current core stays deterministic:

```text
video -> MediaPipe pose -> push-up reps -> rule errors + scores -> annotated frames
```

LLM is added only after analysis:

```text
analysis result JSON -> LangGraph feedback graph -> Vietnamese coaching text
```

The LLM must not detect pose errors from scratch. It only explains validated errors that already come from `push_up/rules.py` and `push_up/evaluator.py`.

## Recommended NVIDIA Model

Default model:

```text
nvidia/nvidia-nemotron-nano-9b-v2
```

Reason:

- The task is short Vietnamese coaching text generation from structured JSON, not long visual reasoning.
- Low latency matters because feedback is generated inside the Reflex request flow.
- It is strong enough for instruction following and agentic workflows.
- Cost/latency is more appropriate than larger models for this use case.

Upgrade option:

```text
nvidia/nemotron-3-nano-30b-a3b
```

Use this if the 9B model produces weak Vietnamese, ignores formatting, or needs stronger reasoning across many rep-level errors.

Do not start with a vision-language model. The app already has pose landmarks and error labels; sending frames/video to a VLM would add cost, latency, and privacy risk without improving the core decision logic.

## Environment

Add these variables:

```env
NVIDIA_API_KEY=nvapi-...
NVIDIA_MODEL=nvidia/nvidia-nemotron-nano-9b-v2
```

Dependencies:

```text
langgraph
langchain-nvidia-ai-endpoints
```

## LangGraph Design

Use a small graph, not a free-form agent loop.

```text
START
  -> build_evidence
  -> generate_feedback
  -> validate_feedback
  -> END
```

### State

```python
class FeedbackState(TypedDict):
    analysis: dict
    evidence: dict
    feedback: str
    warnings: list[str]
```

### Node: build_evidence

Input: full result from `analyze_pushup()`.

Output: compact evidence object for the LLM.

Keep only:

- overall score
- student rep count
- expert rep count
- main errors with count/severity/guidance
- top 3 weakest reps
- rep-level score and error labels

Do not send image bytes or video paths to the text LLM.

### Node: generate_feedback

Use `ChatNVIDIA` and a strict prompt.

Prompt rules:

- Vietnamese only.
- Maximum 120-150 words.
- Do not invent errors outside `evidence`.
- Mention the main repeated error first.
- Include one correction cue for the next set.
- Include one drill.
- If no errors, encourage maintenance and tempo control.

### Node: validate_feedback

Fast deterministic validation:

- If empty, use fallback summary.
- If too long, trim or ask model to rewrite shorter.
- If it mentions an error not in `main_errors` or `rep_results`, discard and use fallback.

## Integration Points

Add a new file:

```text
push_up/feedback_graph.py
```

Expose:

```python
def generate_coach_feedback(analysis_result: dict) -> str:
    ...
```

Then in `push_up/analysis_service.py`, after `payload` is built:

```python
payload["coach_feedback"] = generate_coach_feedback(payload)
```

In `reflex_frontend/state.py`, add:

```python
coach_feedback: str = ""
```

Set it after analysis:

```python
self.coach_feedback = result.get("coach_feedback", "")
```

In `reflex_frontend/ui.py`, show it in `results_panel()`.

## Why Not Let LLM Decide The Error Location?

The arrow location should remain deterministic.

Correct responsibility split:

```text
Rule engine -> decides error type
Landmark mapping -> decides arrow target
OpenCV -> draws arrow
LLM -> explains how to fix
```

This avoids hallucinated arrows and keeps the UI explainable.

## Test Plan

Run:

```powershell
python scripts/run_pushup_eval_tests.py
```

Expected behavior:

- `template_vs_template`: near-perfect score, no major errors.
- `hv01_cuoi_dau_thap`: main error should be head misalignment.
- `hv01_hit_nua_rep`: main error should include not deep enough.
- `hv01_khong_gong_bung`: main error should include body alignment or hip sag.
- `hv01_mong_cao`: main error should be hip pike.
- `hv01_rep_sai_rep_dung`: mixed good and bad reps.
- `hv01_tap_dung`: no major errors.
- `hv02_tap_dung`: should auto-flip orientation and produce no major errors.
- `vo_teakwondo`: should be rejected as not push-up.

Log should include:

- compared video names
- detected orientation
- overall score
- student/expert rep count
- per-rep score
- per-rep errors

