# AI Coach - Push-up Video Analysis

Ung dung Reflex phan tich bai tap hit dat tu video. He thong dung MediaPipe Pose de trich xuat landmark, rule engine de phat hien loi ky thuat, DTW de so sanh voi video mau, va tuy chon NVIDIA VLM de sinh feedback chu bang tieng Viet.

## Tinh Nang

- Upload video hoc vien va phan tich theo tung rep.
- So sanh voi video mau `data/templates/push_up_template.mp4`.
- Cham diem tong quan va diem tung rep.
- Phat hien loi rule-based:
  - Chua ha nguoi du sau.
  - Vong lung.
  - Co the chua giu thang.
  - Gap co hoac cui dau qua muc.
  - Nho mong qua cao.
- Ve arrow vao vi tri loi dua tren landmark deterministic.
- Hien thi feedback rule-based va optional feedback tu VLM.
- Phan quyen SQLite: user phan tich video, admin them video mau.
- Batch test tat ca video trong `data/tests` va xuat file JSON tong hop.

## Cai Dat

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Chay App

```powershell
reflex run
```

Mo frontend tai:

```text
http://localhost:3000/
```

## Tai Khoan Va Video Mau

App dung SQLite tai `data/app.db` de luu user va video mau. Dat tai khoan admin
trong `.env` truoc lan chay dau tien:

```env
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change-this-password
```

User co the upload video cua minh va chay phan tich. Chi admin thay trang
`/admin/templates` va co quyen them video mau MP4/MOV.

## Cau Hinh VLM Tuy Chon

Copy `.env.example` thanh `.env` va dien NVIDIA API key:

```env
NVIDIA_API_KEY=nvapi-your-real-nvidia-key
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=deepseek-ai/deepseek-v4-flash
NVIDIA_VISION_MODEL=meta/llama-3.2-11b-vision-instruct
NVIDIA_VISION_MAX_TOKENS=1200
```

Neu khong co API key, app van chay rule-based analysis binh thuong.

## Chay Batch Test

```powershell
python scripts\run_pushup_eval_tests.py
```

Luu artifact anh va arrow:

```powershell
python scripts\run_pushup_eval_tests.py --save-artifacts
```

Bat VLM trong batch test:

```powershell
python scripts\run_pushup_eval_tests.py --save-artifacts --enable-vlm
```

## Tai Lieu

Xem `docs/README.md` de doc map va giai thich chi tiet luong hoat dong hien tai.
