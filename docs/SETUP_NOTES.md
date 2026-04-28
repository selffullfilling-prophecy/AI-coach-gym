# Setup Notes

## Moi Truong

Du an duoc phat trien va test chinh tren Windows voi PowerShell.

Khuyen nghi:

- Python 3.11.
- Virtual environment `.venv`.
- Chay tu repo root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Chay App

```powershell
reflex run
```

Mac dinh Reflex se chay:

- Frontend: `http://localhost:3000/`
- Backend: `http://0.0.0.0:8000`

Neu port ban, Reflex co the chon port khac.

## Cau Hinh VLM

VLM la tuy chon. Neu khong cau hinh NVIDIA API, app van chay rule-based analysis va feedback rule-based.

Tao `.env` tu `.env.example` va dien:

```env
NVIDIA_API_KEY=nvapi-your-real-nvidia-key
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=deepseek-ai/deepseek-v4-flash
NVIDIA_VISION_MODEL=meta/llama-3.2-11b-vision-instruct
NVIDIA_VISION_MAX_TOKENS=1200
```

## Thu Muc Runtime

- `.web/`: Reflex build output, co the xoa.
- `.states/`: Reflex state snapshot trong dev, co the xoa.
- `uploaded_files/`: Reflex upload directory neu dung cau hinh mac dinh.
- `analysis_artifacts/`: ket qua debug/test, artifact anh, JSON test output. Thu muc nay gitignored.
- `.ai-log/`: prompt/test logs tu hook, gitignored.

## Du Lieu Chinh

- Template video: `data/templates/push_up_template.mp4`.
- Template cache: `data/processed/pushup_template.pkl`.
- Browser asset template: `assets/push_up_template.mp4`.
- Test videos: `data/tests/*.mp4`.

## Logging Hook

Theo `AGENTS.md`, prompt logging duoc cau hinh tu dong qua hook. Khong can ghi log prompt thu cong.

Khi clone/chuyen OS, chay:

```powershell
python scripts\setup_hooks.py
```

## Test Batch

Chay nhanh, khong goi VLM:

```powershell
python scripts\run_pushup_eval_tests.py
```

Chay va luu artifact anh:

```powershell
python scripts\run_pushup_eval_tests.py --save-artifacts
```

Chay ca VLM:

```powershell
python scripts\run_pushup_eval_tests.py --save-artifacts --enable-vlm
```
