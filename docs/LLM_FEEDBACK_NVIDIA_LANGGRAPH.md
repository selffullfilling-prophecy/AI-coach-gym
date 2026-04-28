# NVIDIA VLM Feedback

## Vai Tro

VLM la thanh phan phu tro sau khi computer vision va rule engine da phan tich xong. No khong thay the rule engine.

```text
rule engine -> loi chinh + diem + arrow target
VLM         -> feedback chu ngan bang tieng Viet
```

Trong UI, phan nay duoc hien thi la `Feedback tu VLM`.

## Provider Va Model

Ung dung dung NVIDIA endpoint OpenAI-compatible:

```env
NVIDIA_API_KEY=nvapi-your-real-nvidia-key
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=deepseek-ai/deepseek-v4-flash
NVIDIA_VISION_MODEL=meta/llama-3.2-11b-vision-instruct
NVIDIA_VISION_MAX_TOKENS=1200
```

Model text `NVIDIA_MODEL` phuc vu feedback tong quan neu can. Model vision `NVIDIA_VISION_MODEL` nhan anh hoc vien + anh mau de sinh feedback tung rep.

Neu `NVIDIA_API_KEY` thieu hoac bang placeholder, app bo qua VLM va dung fallback rong cho `llm_feedback`.

## Input Cho VLM

Chi rep co rule-based error moi duoc gui sang VLM. Rep khong co loi se dung feedback rule-based on dinh va khong goi VLM, ngay ca khi diem DTW chua cao.

Moi rep loi co the gui:

- Anh hoc vien da ve pose landmark.
- Anh mau da ve pose landmark.
- Rule context gom rep number, score, rule errors, severity, guidance.

Anh duoc ghep ngang trong `push_up.feedback_graph._make_comparison_image()`:

```text
left  = student rep
right = mentor/template rep
```

## Output Mong Doi

VLM phai tra ve mot JSON object ngan:

```json
{
  "is_error": true,
  "visual_error_label": "Nhô mông quá cao",
  "diagnosis": "Học viên đẩy hông lên cao trong rep này.",
  "correction": "Giữ vai và hông di chuyển cùng nhau.",
  "feedback": "Học viên đẩy hông lên cao trong rep này. Giữ vai và hông di chuyển cùng nhau."
}
```

VLM khong tra ve arrow. Arrow duoc tinh deterministic tu landmark trong `analysis_service`.

## Ly Do Khong Dung VLM Cho Arrow

Thu nghiem thuc te cho thay VLM co the tra `x/y` hop le nhung diem do nam tren nen anh, ghe, san tap, hoac vung khong phai co the. Voi ung dung coaching, arrow sai vi tri gay nham lan hon la khong co arrow.

Vi vay:

- Rule engine quyet dinh `primary_error`.
- Landmark cua frame loi quyet dinh target arrow.
- VLM chi bo sung cau feedback de nguoi dung de hieu hon.

## Validation Va Fallback

`feedback_graph.py` co cac lop bao ve:

- Bo qua VLM neu thieu API key.
- Retry mot lan neu response khong parse duoc JSON.
- Phat hien response bi cat do `finish_reason == "length"`.
- Trim feedback qua dai.
- Fallback ve feedback rong neu VLM loi, de rule-based feedback van hien thi.
- Xoa anh so sanh tam `*_vlm_compare.jpg` sau moi lan goi VLM.
- Chi parse JSON hop le hoac Python literal dict; khong sua JSON bang regex rong de tranh lam hong noi dung string.

## Ten Truong Payload

Payload hien tai van giu ten `llm_feedback`, `llm_feedback_source`, `llm_feedback_error` de tranh refactor rong. Ve mat y nghia san pham, day la VLM feedback. UI da hien thi la `Feedback tu VLM`.

## Cach Test

Mac dinh batch test tat VLM:

```powershell
python scripts\run_pushup_eval_tests.py
```

Bat VLM that:

```powershell
python scripts\run_pushup_eval_tests.py --save-artifacts --enable-vlm
```

Khi bat VLM, can dam bao `.env` co `NVIDIA_API_KEY` hop le.
