# AGENTS.md

## Stack

- Primary frontend: Reflex in `reflex_frontend/`.
- Legacy frontend: Streamlit in `main.py`; keep it working unless explicitly asked to remove it.
- Backend analysis logic: `push_up/`.
- Python environment: activate `.venv` before running Python, Reflex, or tests.

## Reflex App

- Entry config: `rxconfig.py`.
- App module: `reflex_frontend/reflex_frontend.py`.
- UI components and visual tokens: `reflex_frontend/ui.py`.
- State, upload, and event handlers: `reflex_frontend/state.py`.

## UI Rules

- Product name shown in UI: `AI Coach`.
- Keep the app focused on home, exercise catalog, and the selected exercise analysis flow.
- Use short Vietnamese copy and avoid technical terms such as DTW, pose embedding, and kinematics in the user UI.
- Prefer simple cards, clear CTA buttons, and readable spacing.
- Do not introduce new frontend frameworks.

## Verification

- Run syntax checks after edits:

```bash
source .venv/bin/activate && python -m py_compile reflex_frontend/*.py push_up/*.py rxconfig.py
```

- Run Reflex locally:

```bash
source .venv/bin/activate && reflex run
```
