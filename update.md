# De xuat nang cap source A20-App-032

Ngay ra soat: 2026-05-09

## Tom tat hien trang

Source hien tai la ung dung Python cho AI Coach Gym, gom:

- Frontend/web app bang Reflex trong `reflex_frontend/`.
- Core phan tich hit dat trong `push_up/`.
- Core phan tich Taekwondo trong `taekwondo/`.
- SQLite auth/template/exercise registry qua `data/app.db` runtime.
- Scripts ho tro batch test, AI prompt logging va setup hook trong `scripts/`.
- Media/model/cache/artifact nam trong `assets/`, `data/`, `taekwondo/cache/`, `analysis_artifacts/`.

Kien truc hien chay duoc, nhung source dang bi tron nhieu lop trach nhiem: UI, state, upload, database, xu ly video, scoring, LLM feedback va artifact handling nam kha gan nhau. Neu muon scale them bai tap, them API, them worker xu ly video, hoac tach frontend/backend thi nen refactor theo cac muc duoi day.

## Viec nen lam truoc

### 1. Tach source runtime khoi artifact/cache

Nen de repo chi chua source, config, test va asset mau that su can version. Cac file sinh ra trong qua trinh phan tich nen nam ngoai git.

Can xem lai:

- `taekwondo/cache/v6/...` va `taekwondo/.cache/v4/...` dang duoc track trong git.
- `data/processed/*.pkl` la cache binary co the tao lai tu video mau.
- `assets/templates/admin/*.mp4` va `data/templates/admin/*.mp4` dang duplicate cung mot video admin.
- Root co `pose_landmarker.task` va `taekwondo/pose_landmarker.task`, nen chi giu mot ban canonical.
- `src/` hien chi con `__pycache__`, nen xoa khoi repo/workspace neu khong dung.
- `analysis_artifacts/`, `.web/`, `.venv/`, `.states/` dung la runtime/generated, khong nen dua vao luong source.

De scale sach hon:

```text
app/
  api/              # FastAPI routes neu tach backend
  web/              # Reflex UI hoac frontend moi
  core/
    video/
    pose/
    scoring/
    feedback/
  exercises/
    pushup/
    taekwondo/
  infrastructure/
    db/
    storage/
    settings.py
tests/
assets/             # chi asset public/mau nho can version
data/templates/     # chi template mau can version
runtime/            # gitignored: uploads, cache, results
```

### 2. Tach file qua lon thanh module nho

Cac file can uu tien tach:

- `reflex_frontend/ui.py` khoang 2090 dong: tach thanh `components/`, `pages/`, `theme.py`.
- `reflex_frontend/state.py` khoang 779 dong: tach state auth, pushup, taekwondo, admin/template.
- `push_up/analysis_service.py` khoang 870 dong: tach cache, artifact rendering, summary/serialization, arrow drawing.
- `push_up/feedback_graph.py` khoang 471 dong: tach LLM client, prompt builder, JSON parser/validator.
- `taekwondo/analysis_service.py` khoang 395 dong: tach cache, compare, moment renderer, serializer.

Muc tieu la moi module chi lam mot viec. Khi them bai tap moi, khong can sua mot file state/UI khong lo.

### 3. Chuan hoa interface cho moi bai tap

Hien `push_up` va `taekwondo` co pipeline rieng, output dict rieng. Nen tao contract chung:

```python
class ExerciseAnalyzer(Protocol):
    slug: str

    def prepare_template(self, template_id: str | None = None) -> TemplateStatus:
        ...

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        ...
```

Nen co cac model chung:

- `AnalysisRequest`: video path, exercise slug, template id, options.
- `AnalysisResult`: error, score, summary, coach feedback, artifacts, debug.
- `RepResult` cho bai tap theo rep nhu push-up.
- `MomentResult` cho bai tap chuoi dong tac nhu Taekwondo.

Lam vay se giup API, UI, scripts dung chung logic thay vi moi noi tu build dict.

### 4. Dua settings ve mot noi

Hien config dang nam rai rac:

- `.env.example`
- `rxconfig.py`
- constants trong `push_up/analysis_service.py`
- constants trong `taekwondo/analysis_service.py`
- NVIDIA config trong `push_up/feedback_graph.py` va `taekwondo/coach_feedback.py`

Nen tao `app/infrastructure/settings.py` dung Pydantic Settings hoac dataclass, gom:

- duong dan root, upload dir, artifact dir, cache dir
- database URL/path
- NVIDIA/OpenAI config
- model path MediaPipe
- runtime flags: enable VLM, save artifacts, cache version

Ket qua: de deploy hon, de test hon, va tranh hard-code path.

### 5. Thay raw dict bang schema ro rang

Core hien tra ve nhieu `dict` long nhau. Cach nay nhanh luc prototype, nhung de gay loi khi UI/API doi key.

Nen dung Pydantic models hoac dataclass cho:

- user/session
- exercise/template
- analysis result
- rep errors
- scoring profile
- artifact paths

Neu dung FastAPI, Pydantic models se dung truc tiep lam request/response schema.

### 6. Tach database access thanh repository layer

Hien SQLite logic nam trong:

- `push_up/auth_store.py`
- `push_up/template_registry.py`
- `push_up/exercise_registry.py`

Nen gom vao `infrastructure/db/`:

- `auth_repository.py`
- `template_repository.py`
- `exercise_repository.py`
- migration/init schema rieng

Them migration tool nhe nhu Alembic neu ve sau dung PostgreSQL. SQLite van duoc cho local/prototype, nhung neu nhieu user upload video va queue job thi PostgreSQL se tot hon.

### 7. Doi xu ly video nang sang background job

Phan tich MediaPipe/OpenCV la tac vu CPU/I/O nang. Hien Reflex goi `rx.run_in_thread`, dung duoc cho demo nhung khong phu hop khi nhieu user.

Nen thiet ke:

- API nhan upload -> tao `analysis_job`.
- Worker xu ly video rieng.
- UI poll/WebSocket/SSE lay tien do.
- Luu result/artifact vao storage.

Lua chon nhe:

- Ban dau: `BackgroundTasks` cua FastAPI + SQLite job table.
- Tot hon: Redis Queue/RQ, Celery, Dramatiq hoac Arq.

### 8. Don dep legacy/dead code

Nen xu ly:

- `test.py` la bai toan ghep cap, khong lien quan app. Dua ra `scratch/` hoac xoa.
- `taekwondo/tmp.py` chi la block comment legacy, nen xoa hoac dua vao docs neu con gia tri.
- `taekwondo/app.py` la Streamlit app cu, trong khi app chinh la Reflex. Nen danh dau legacy ro rang hoac tach `legacy/streamlit_taekwondo_app.py`.
- README dang noi `docs/README.md` nhung folder `docs` khong ton tai. Can tao docs hoac sua link.
- `data/templates/templates.json` co ve khong con la source of truth vi da co SQLite `sample_videos`.

### 9. Tang test coverage

Hien moi co test cho `exercise_registry`. Nen them test cho cac vung rui ro:

- `push_up.rules`: tung rule voi frame gia lap.
- `push_up.similarity`: segment rep, normalize, valid exercise.
- `push_up.evaluator`: score cap theo severity, error aggregation.
- `push_up.template_registry`: safe id, duplicate id, path resolve.
- `taekwondo.analysis_service`: segment selection, source frame mapping, top joints.
- `auth_store`: hash/verify, create/authenticate user bang temp DB.
- API contract neu them FastAPI.

Khong can test video full moi lan CI vi nang. Nen co unit test nhanh va mot script integration video chay thu cong/nightly.

### 10. Chuan hoa dependency va tooling

`requirements.txt` hien co ca Reflex, Streamlit, OpenCV, MediaPipe, LLM libs, test/runtime chung mot file. Nen tach:

- `requirements.txt` hoac `pyproject.toml` cho runtime chinh.
- `requirements-dev.txt` cho pytest/ruff/mypy.
- optional group cho `streamlit` neu giu app legacy.

Nen them:

- `ruff` format/lint
- `pytest`
- `mypy` hoac pyright o muc co chon loc
- script `python -m pytest`
- CI chay unit test/lint nhanh

## Co nen dung FastAPI backend khong?

Co. Dung FastAPI backend la huong phu hop neu muc tieu la source gon hon, de scale hon, va frontend/backend tach bach hon.

FastAPI dac biet hop voi repo nay vi:

- Core hien da la Python, co the giu MediaPipe/OpenCV/NumPy/Pandas hien tai.
- Cac ham `analyze_pushup()` va `analyze_taekwondo()` co the boc thanh API endpoint.
- Pydantic schema giup response ro rang hon thay vi dict long nhau.
- Upload video, job status, artifact URL, auth, admin template deu la API resource tu nhien.
- De scale bang worker rieng hon Reflex state monolith.

Kien truc de xuat:

```text
Frontend Reflex/React
        |
        | HTTP/WebSocket
        v
FastAPI backend
  /auth/login
  /auth/register
  /exercises
  /templates
  /analyses
  /analyses/{id}
  /analyses/{id}/artifacts/{name}
        |
        v
Service layer
  PushupAnalyzer
  TaekwondoAnalyzer
        |
        v
Worker + storage + database
```

Endpoint toi thieu nen co:

- `POST /auth/login`
- `POST /auth/register`
- `GET /exercises`
- `GET /templates?exercise=pushup`
- `POST /templates` cho admin upload video mau
- `POST /analyses` upload video va tao job
- `GET /analyses/{analysis_id}` lay status/result
- `GET /analyses/{analysis_id}/artifacts/{filename}` xem anh/frame ket qua

Luu y khi chuyen sang FastAPI:

- Khong nen de request HTTP doi truc tiep den khi xu ly video xong neu video dai. Nen tao job async/background.
- Upload/artifact phai co storage abstraction, khong hard-code `rx.get_upload_dir()`.
- Auth nen chuyen sang JWT/session cookie ro rang, khong de state frontend la nguon xac thuc duy nhat.
- CORS va gioi han kich thuoc upload can cau hinh.
- MediaPipe model nen load/cache hop ly trong worker de tranh khoi tao moi request.

## Roadmap de lam gon ma it rui ro

### Giai doan 1: Don dep va on dinh

- Xoa/di chuyen `test.py`, `taekwondo/tmp.py`, pycache trong `src/`.
- Sua README link `docs/README.md`.
- Dua cache/artifact ra runtime ignored.
- Giam duplicate model/video template.
- Them unit test cho registry, rules, auth, template path.

### Giai doan 2: Refactor noi bo nhung giu Reflex

- Tach `ui.py` thanh pages/components/theme.
- Tach `state.py` thanh state theo domain.
- Tao schema chung cho analysis result.
- Tach service/artifact/cache trong `push_up` va `taekwondo`.
- Tao settings module duy nhat.

### Giai doan 3: Them FastAPI song song

- Tao `app/api/main.py`.
- Boc lai `analyze_pushup()` va `analyze_taekwondo()` sau service interface.
- Them endpoint upload/job/result.
- Reflex frontend goi API thay vi goi service truc tiep.
- Giu scripts batch test dung service layer chung.

### Giai doan 4: Scale production

- Them worker queue.
- Chuyen DB sang PostgreSQL neu can nhieu user/job.
- Luu artifact vao object storage neu deploy cloud.
- Them observability: structured logs, job metrics, error tracking.
- Them CI lint/test va contract tests cho API.

## Ket luan

Neu chi demo local, Reflex monolith hien tai van du. Neu muon source gon, de maintain va scale nhieu bai tap/nhieu user, nen tach FastAPI backend. Cach tot nhat la khong rewrite mot lan; hay refactor service/schema/settings truoc, sau do them FastAPI lam lop API mong boc quanh core da tach.
