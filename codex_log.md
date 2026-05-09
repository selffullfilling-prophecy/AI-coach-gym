# Codex change log

Ngay: 2026-05-09

## Muc tieu

- Dinh hinh lai cau truc du an theo huong co package `app/` lam lop ung dung moi.
- Trien khai backend FastAPI ban dau, chay song song voi Reflex hien tai.
- Giu lai core phan tich hien co trong `push_up/` va `taekwondo/`, chua rewrite pipeline MediaPipe/OpenCV.

## Thay doi da thuc hien

### 1. Tao cau truc FastAPI moi

Them package:

- `app/__init__.py`
- `app/api/__init__.py`
- `app/api/main.py`
- `app/api/routes/__init__.py`
- `app/api/routes/health.py`
- `app/api/routes/auth.py`
- `app/api/routes/exercises.py`
- `app/api/routes/templates.py`
- `app/api/routes/analyses.py`
- `app/core/__init__.py`
- `app/core/config.py`
- `app/schemas/__init__.py`
- `app/schemas/common.py`
- `app/schemas/auth.py`
- `app/schemas/exercises.py`
- `app/schemas/templates.py`
- `app/schemas/analysis.py`
- `app/services/__init__.py`
- `app/services/bootstrap.py`
- `app/services/files.py`
- `app/services/analysis_jobs.py`

### 2. FastAPI entrypoint

Them `app/api/main.py`:

- Tao `create_app()`.
- Khoi tao runtime bang `initialize_runtime()`.
- Cau hinh CORS cho frontend local `localhost:3000`.
- Mount static upload/artifact directory tai `/uploads`.
- Dang ky cac router: health, auth, exercises, templates, analyses.
- Export bien ASGI `app` de chay bang `uvicorn app.api.main:app`.

### 3. Settings/runtime config

Them `app/core/config.py`:

- Dinh nghia `Settings` bang dataclass.
- Doc `.env` bang `python-dotenv`.
- Cau hinh:
  - `AI_COACH_APP_NAME`
  - `AI_COACH_API_VERSION`
  - `AI_COACH_UPLOAD_DIR`
  - `AI_COACH_UPLOAD_URL_PREFIX`
  - `AI_COACH_CORS_ORIGINS`
- Mac dinh upload/artifact nam trong temp dir `a20_app_fastapi_uploads` de khong lam ban repo.

### 4. Bootstrap database/runtime

Them `app/services/bootstrap.py`:

- Tao upload dir.
- Goi lai init DB hien co:
  - `init_auth_db()`
  - `init_exercise_db()`
  - `init_template_db()`

### 5. API auth

Them `app/api/routes/auth.py` va schema `app/schemas/auth.py`:

- `POST /auth/login`: goi `push_up.auth_store.authenticate`.
- `POST /auth/register`: goi `push_up.auth_store.create_user`.
- Tra ve `username` va `role`.

Ghi chu: day moi la auth API co ban, chua co JWT/session token. Buoc production nen bo sung JWT hoac secure cookie.

### 6. API exercises

Them `app/api/routes/exercises.py` va schema `app/schemas/exercises.py`:

- `GET /exercises`: tra danh sach bai tap tu `push_up.exercise_registry.list_exercises`.
- `POST /exercises`: tao bai tap moi qua `create_exercise`.

### 7. API templates

Them `app/api/routes/templates.py` va schema `app/schemas/templates.py`:

- `GET /templates`: list video mau theo `exercise` va `active_only`.
- `POST /templates`: upload video mau MP4/MOV, luu tam vao upload dir, sau do goi `push_up.template_registry.create_template`.

### 8. API analysis jobs

Them `app/api/routes/analyses.py` va `app/services/analysis_jobs.py`:

- `POST /analyses`: nhan multipart upload video va tao job.
- `GET /analyses/{job_id}`: lay status/result cua job.
- Job store hien la in-memory, phu hop prototype/local.
- Backend dung `BackgroundTasks` de xu ly sau khi tra `202 Accepted`.
- Push-up job goi `push_up.analysis_service.analyze_pushup`.
- Taekwondo job goi `taekwondo.analysis_service.analyze_taekwondo`.
- Response tu job tu dong gom `artifact_urls` dua tren `rep_results` hoac `artifact_relpaths`.
- Analyzer `push_up` va `taekwondo` duoc lazy import ben trong luc chay job, de backend co the import/khoi dong route co ban ma khong keo ngay dependency CV nang nhu `cv2`.

Ghi chu scale: in-memory job se mat khi restart server va khong chia se duoc giua nhieu process. Nen doi sang SQLite/PostgreSQL job table + worker queue o giai doan tiep theo.

### 9. Upload file helper

Them `app/services/files.py`:

- `safe_filename()` de chuan hoa ten file upload.
- `save_upload_file()` de luu `UploadFile` vao thu muc runtime.

### 10. Dependency va README

Cap nhat `requirements.txt`:

- Them `fastapi>=0.115.0`.
- Them `python-multipart>=0.0.9` cho multipart form upload.
- Them `uvicorn[standard]>=0.30.0`.

Cap nhat `README.md`:

- Them muc chay FastAPI backend.
- Ghi cac endpoint co ban va cach poll analysis job.

### 11. Test co ban

Them `tests/test_fastapi_backend.py`:

- Test `GET /health`.
- Test `GET /exercises` co built-in slug `pushup` va `taekwondo`.
- Test duoc viet bang `unittest` de co the chay bang stdlib test runner; van co the chay qua `pytest` neu moi truong co cai.

## Chua thuc hien trong buoc nay

- Chua di chuyen module cu `push_up/`, `taekwondo/`, `reflex_frontend/` sang package moi de tranh pha app dang chay.
- Chua doi Reflex frontend sang goi FastAPI.
- Chua tao JWT/session token.
- Chua tao persistent job table/worker queue.
- Chua xoa cache/binary/legacy file khoi git.

## Kiem tra da chay

Da cai them dependency toi thieu vao `.venv` de kiem tra backend:

- `fastapi`
- `python-multipart`
- `uvicorn[standard]`
- `httpx`
- `pytest`

Lenh da chay thanh cong:

```powershell
python -m unittest tests.test_fastapi_backend tests.test_exercise_registry
python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py
python -m compileall app tests\test_fastapi_backend.py
python -c "from app.api.main import app; print(app.title)"
```

Ket qua:

- `unittest`: 4 tests OK.
- `pytest`: 4 passed.
- `compileall`: khong co loi cu phap.
- Import FastAPI app in ra `AI Coach Gym API`.
- Da khoi dong thu Uvicorn tai `http://127.0.0.1:8000` trong qua trinh verification va `GET /health` tra ve `{"status":"ok","app":"AI Coach Gym API","version":"0.1.0"}`.
- Luu y: process Uvicorn nen duoc chay bang command ben duoi trong terminal rieng khi can dung lien tuc; background process khoi dong tu tool verification khong duoc giu song on dinh trong phien nay.

## Cap nhat tiep theo: Noi Reflex sang FastAPI

Ngay: 2026-05-09

### Muc tieu

- Doi luong phan tich video push-up va Taekwondo trong Reflex sang goi FastAPI backend.
- Giu UI hien tai va state fields hien co de tranh refactor lon.
- Giu auth/template/admin trong Reflex tam thoi; chi doi luong analysis.

### Thay doi backend

- Cap nhat `app/schemas/analysis.py`:
  - Them `TaekwondoMomentsRequest`.
  - Them `TaekwondoMomentsResponse`.
- Cap nhat `app/services/analysis_jobs.py`:
  - Them `refresh_taekwondo_moments()` cho job Taekwondo da succeed.
  - Goi `render_taekwondo_moments()` trong backend bang `snapshot_relpath` da luu trong result.
  - Merge artifact relpaths moi vao result cua job.
- Cap nhat `app/api/routes/analyses.py`:
  - Them `POST /analyses/{job_id}/moments`.
  - Tra 404 neu job khong ton tai, 400 neu job khong san sang hoac khong phai Taekwondo.

### Thay doi Reflex frontend

- Them `reflex_frontend/api_client.py`:
  - Doc `AI_COACH_API_BASE_URL`, mac dinh `http://127.0.0.1:8000`.
  - `start_analysis_job()` upload video local cua Reflex len FastAPI.
  - `get_analysis_job()` poll job status/result.
  - `refresh_taekwondo_moments_job()` goi endpoint refresh moments.
  - Normalize artifact paths thanh URL day du `{AI_COACH_API_BASE_URL}/uploads/...`.
  - Boc loi ket noi `httpx` thanh `ApiClientError` de UI hien thong bao ro khi backend chua chay.
- Cap nhat `reflex_frontend/state.py`:
  - `run_analysis()` khong goi `analyze_pushup()` truc tiep nua; tao/poll FastAPI job `exercise=pushup`.
  - `run_taekwondo_analysis()` khong goi `analyze_taekwondo()` truc tiep nua; tao/poll FastAPI job `exercise=taekwondo`.
  - Them `analysis_job_id` va `tk_analysis_job_id`.
  - `refresh_taekwondo_moments()` goi FastAPI endpoint moments bang `tk_analysis_job_id`.
  - Khong luu artifact backend vao danh sach can xoa boi Reflex, vi backend dang so huu upload/artifact runtime.
  - Lazy-import cac ham template cache cu de Reflex frontend co the import/khoi dong ma khong can keo ngay dependency CV nang nhu `cv2`.
- Cap nhat `reflex_frontend/ui.py`:
  - `frame_image()` dung path/URL truc tiep de hien anh artifact backend.

### Cau hinh/tai lieu

- Cap nhat `.env.example`:
  - Them `AI_COACH_API_BASE_URL=http://127.0.0.1:8000`.
  - Them `AI_COACH_CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`.
- Cap nhat `README.md`:
  - Ghi cach dat `AI_COACH_API_BASE_URL` khi Reflex goi FastAPI.
- Cap nhat `tests/test_fastapi_backend.py`:
  - Them test 404 cho job khong ton tai.
  - Them test 404 cho refresh moments voi job khong ton tai.

### Kiem tra sau khi noi Reflex

Lenh da chay thanh cong:

```powershell
python -m compileall app reflex_frontend tests\test_fastapi_backend.py
python -m unittest tests.test_fastapi_backend tests.test_exercise_registry
python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py
python -c "from reflex_frontend.api_client import artifact_url; print(artifact_url('analysis/x.jpg'))"
python -c "from reflex_frontend.state import AnalysisState; print('state import ok')"
python -c "from reflex_frontend.reflex_frontend import app; print(type(app).__name__)"
```

Ket qua:

- `compileall`: khong co loi cu phap trong `app`, `reflex_frontend`, test backend.
- `unittest`: 6 tests OK.
- `pytest`: 6 passed.
- `artifact_url('analysis/x.jpg')` tra ve `http://127.0.0.1:8000/uploads/analysis/x.jpg`.
- Import `reflex_frontend.state` thanh cong.
- Import `reflex_frontend.reflex_frontend.app` thanh cong, in ra `App`.

## Cach chay backend

```powershell
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

Kiem tra nhanh:

```powershell
python -m unittest tests.test_fastapi_backend
```

## Cap nhat tiep theo: Frontend moi serve boi FastAPI

Ngay: 2026-05-09

### Ly do

- Khi mo `http://127.0.0.1:8000/`, FastAPI cu tra 404 vi chua co route frontend.
- Request `/_event` la WebSocket cua Reflex, khong thuoc FastAPI, nen bi 403 khi browser/Reflex client tro nham vao port 8000.
- De don gian hoa kien truc, them frontend moi duoc serve truc tiep boi FastAPI; Reflex giu lai nhu legacy UI.

### Thay doi

- Them `app/web/index.html`:
  - Giao dien upload/phan tich cho push-up va Taekwondo.
  - Co tab chon bai tap, preview video hoc vien, template picker cho push-up, progress job, metric cards, rep cards, moment cards.
- Them `app/web/styles.css`:
  - Layout dashboard 2 cot, sidebar, cards, responsive mobile, palette sang/ro.
- Them `app/web/app.js`:
  - Goi `GET /health`, `GET /templates?exercise=pushup`.
  - Upload video bang `POST /analyses`.
  - Poll `GET /analyses/{job_id}`.
  - Refresh Taekwondo moments bang `POST /analyses/{job_id}/moments`.
- Cap nhat `app/core/config.py`:
  - Them `web_dir`.
- Cap nhat `app/api/main.py`:
  - Mount `/static` tu `app/web`.
  - Them route `/` tra `app/web/index.html`.
- Cap nhat `README.md`:
  - Ghi ro UI moi nam tai `http://127.0.0.1:8000/`.
  - Reflex la UI cu/legacy.
- Cap nhat `tests/test_fastapi_backend.py`:
  - Them test root route serve frontend va co text `AI Coach Gym`.

### Kiem tra sau frontend moi

Lenh da chay thanh cong:

```powershell
python -m compileall app reflex_frontend tests\test_fastapi_backend.py
python -m unittest tests.test_fastapi_backend tests.test_exercise_registry
python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py
python -c "from app.api.main import app; print(app.title)"
python -c "from fastapi.testclient import TestClient; from app.api.main import app; c=TestClient(app); print(c.get('/').status_code, 'AI Coach Gym' in c.get('/').text, c.get('/static/app.js').status_code)"
```

Ket qua:

- `compileall`: khong co loi cu phap.
- `unittest`: 7 tests OK.
- `pytest`: 7 passed.
- FastAPI app import thanh cong.
- `GET /` tra 200, HTML co `AI Coach Gym`.
- `GET /static/app.js` tra 200.

## Cap nhat tiep theo: Khoi phuc dang nhap/dang ky va phan quyen

Ngay: 2026-05-09

### Ly do

- Frontend moi ban dau thieu cac phan trong giao dien cu: dang nhap, dang ky, user/admin.
- Can user dang nhap moi duoc phan tich video.
- Can admin co khu vuc them bai tap.

### Thay doi backend

- Cap nhat `app/api/routes/auth.py`:
  - `POST /auth/register` luon tao role `user`, khong tin role client gui len.
- Cap nhat `app/api/routes/exercises.py`:
  - `POST /exercises` yeu cau header `X-AI-Coach-Role: admin`.
### Thay doi frontend

- Cap nhat `app/web/index.html`:
  - Them account panel o sidebar.
  - Them form dang nhap/dang ky.
  - Them badge tai khoan tren topbar.
  - Them admin panel de them bai tap moi.
- Cap nhat `app/web/app.js`:
  - Luu user vao `localStorage`.
  - Dang nhap qua `POST /auth/login`.
  - Dang ky qua `POST /auth/register`.
  - Dang xuat va reset giao dien phu thuoc user.
  - Disable phan tich neu chua dang nhap.
  - Chi hien admin panel neu `role === "admin"`.
  - Gui header role/user khi goi API them bai tap.
- Cap nhat `app/web/styles.css`:
  - Them style cho account panel, auth form, admin form, success alert.
- Cap nhat `README.md`:
  - Ghi ro UI moi co dang nhap/dang ky, user analysis, admin management.
- Cap nhat `tests/test_fastapi_backend.py`:
  - Them test `POST /exercises` khong co admin header thi 403.

### Kiem tra sau auth/admin UI

Lenh da chay thanh cong:

```powershell
python -m compileall app reflex_frontend tests\test_fastapi_backend.py
python -m unittest tests.test_fastapi_backend tests.test_exercise_registry
python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py
python -c "from fastapi.testclient import TestClient; from app.api.main import app; c=TestClient(app); print(c.get('/').status_code, c.get('/static/app.js').status_code, c.get('/static/styles.css').status_code)"
python -c "from fastapi.testclient import TestClient; from app.api.main import app; c=TestClient(app); html=c.get('/').text; print('auth-panel' in html, 'admin-panel' in html, 'Đăng nhập' in html)"
```

Ket qua:

- `compileall`: khong co loi cu phap.
- `unittest`: 8 tests OK.
- `pytest`: 8 passed.

## Cap nhat tiep theo: Dua giao dien chinh ve Reflex cu

Ngay: 2026-05-09

### Ly do

- Yeu cau moi: giu cau truc giao dien nhu truoc khi sua backend, khong doi layout chinh.
- Giao dien chinh phai la Reflex cu, co dang nhap/dang ky, user/admin, admin them bai tap.
- FastAPI chi nen la backend API.

### Thay doi

- Cap nhat `app/api/main.py`:
  - Go bo route `/` serve static frontend.
  - Go bo mount `/static`.
  - Giu mount `/uploads` de serve artifact backend.
- Cap nhat `app/core/config.py`:
  - Go bo `web_dir`.
- Xoa frontend tinh moi:
  - `app/web/index.html`
  - `app/web/styles.css`
  - `app/web/app.js`
- Giu giao dien Reflex trong `reflex_frontend/` lam UI chinh.
- Giu cac thay doi ket noi backend trong `reflex_frontend/state.py`:
  - Push-up va Taekwondo goi FastAPI job.
  - Chua dang nhap thi khong phan tich duoc.
  - Admin van co chuc nang them bai tap trong giao dien cu.
- Cap nhat `README.md`:
  - `reflex run` la giao dien chinh tai `http://localhost:3000/`.
  - `uvicorn app.api.main:app ...` la backend API tai `http://127.0.0.1:8000`.
- Cap nhat test:
  - `GET /` cua FastAPI tra 404 de tranh nham backend la frontend.

### Kiem tra sau khi dua UI ve Reflex

Lenh da chay thanh cong:

```powershell
python -m compileall app reflex_frontend tests\test_fastapi_backend.py
python -m unittest tests.test_fastapi_backend tests.test_exercise_registry
python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py
python -c "from reflex_frontend.reflex_frontend import app; print(type(app).__name__)"
python -c "from fastapi.testclient import TestClient; from app.api.main import app; c=TestClient(app); print(c.get('/').status_code, c.get('/health').status_code, c.get('/uploads/no-file').status_code)"
```

Ket qua:

- `compileall`: khong co loi cu phap.
- `unittest`: 8 tests OK.
- `pytest`: 8 passed.
- Reflex app import thanh cong, in ra `App`.
- FastAPI `GET /` tra 404, `GET /health` tra 200.
- `GET /`, `/static/app.js`, `/static/styles.css` deu tra 200.
- HTML root co `auth-panel`, `admin-panel`, va text `Đăng nhập`.

### Dieu chinh theo yeu cau giu cau truc giao dien

- Bo form them video mau khoi frontend moi de admin panel chi con dung chuc nang "Them bai tap moi".
- Giu nguyen bo cuc hien co cua giao dien, chi dieu chinh hanh vi va noi dung admin panel.
- Cap nhat test root:
  - Co `auth-panel`.
  - Co `admin-panel`.
  - Co `exercise-form`.
  - Khong con `template-form`.
- Kiem tra lai:
  - `compileall`: OK.
  - `unittest`: 8 tests OK.
  - `pytest`: 8 passed.

## Cap nhat tai lieu kien truc backend

Ngay: 2026-05-09

### Ly do

- Can co mot file `.md` mo ta ro backend FastAPI hien tai dang hoat dong nhu the nao.
- Can tra loi ro viec co nen dua core `push_up`, `taekwondo` va cac bai tap sau nay vao folder `app/` hay khong.
- Can danh gia viec dat frontend moi trong folder `web/`.

### Thay doi

- Tao `BACKEND_ARCHITECTURE.md`.
- Mo ta entry point `app/api/main.py`, router API, cau hinh, auth, phan quyen, analysis job, upload/artifact va gioi han cua in-memory job store.
- De xuat cau truc `app/exercises/` cho core bai tap.
- De xuat dung folder root-level `web/` cho frontend moi.

## Sua loi chay truc tiep `app/api/main.py`

Ngay: 2026-05-09

### Ly do

- Khi user `cd app/api` roi chay `python main.py`, Python chi dua folder `app/api` vao import path nen khong tim thay package goc `app`.
- Loi gap phai: `ModuleNotFoundError: No module named 'app'`.

### Thay doi

- Cap nhat `app/api/main.py` de them project root vao `sys.path` khi file duoc chay truc tiep.
- Them block `if __name__ == "__main__"` de `python main.py` khoi dong uvicorn tai `127.0.0.1:8000`.
- Cach chay khuyen nghi van la chay tu project root: `uvicorn app.api.main:app --reload --host 127.0.0.1 --port 8000`.

### Kiem tra

- `python -m compileall app tests\test_fastapi_backend.py tests\test_exercise_registry.py`: OK.
- `python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py`: 8 passed.
- `npm run build` trong `frontend/`: thanh cong, co route moi `/auth/google/callback` va `/api/auth/google/access-token`.
- `npm run lint` trong `frontend/`: 0 errors, con cac warning cu ve font link va artifact `<img>`.

## Lam Google fallback button hoat dong ro rang hon

Ngay: 2026-05-10

### Ly do

- User bao nut da hien `CONTINUE WITH GOOGLE` nhung bam khong co phan hoi.
- Kha nang loi nam o fallback click path khi Google GIS script chua load, hoac browser khong ho tro/chan API sinh state.

### Thay doi

- Cap nhat `frontend/src/components/auth/GoogleSignInButton.tsx`:
  - Khong phu thuoc duy nhat vao `crypto.randomUUID`; co fallback state tu timestamp/random.
  - Bat loi khi tao redirect URL va hien loi tren UI.
  - Khi click fallback button, hien trang thai `OPENING GOOGLE...`.
  - Them link fallback rieng: "Google script không tải được. Bấm vào đây..." de mo Google redirect.

### Kiem tra

- `npm run build` trong `frontend/`: thanh cong.
- `npm run lint` trong `frontend/`: 0 errors, con warning cu ve font link va artifact `<img>`.

- `python -m compileall app\api\main.py`: OK.
- Chay tu `app/api` bang `python -c "import runpy; d=runpy.run_path('main.py', run_name='not_main'); print(type(d['app']).__name__)"`: in ra `FastAPI`.

## Chuyen core push-up vao `app/exercises`

Ngay: 2026-05-09

### Ly do

- User muon dua core cac bai tap vao trong folder `app`, truoc mat lam voi `push_up`, `taekwondo` de sau.
- Muc tieu la gom business logic backend ve mot namespace ro rang va de scale them bai tap moi.

### Thay doi

- Tao package `app/exercises/`.
- Chuyen cac module core push-up sang `app/exercises/push_up/`:
  - `analysis_service.py`
  - `auth_store.py`
  - `engine.py`
  - `evaluator.py`
  - `exercise_registry.py`
  - `feedback_graph.py`
  - `processor.py`
  - `rules.py`
  - `similarity.py`
  - `template_registry.py`
- Cap nhat import noi bo push-up tu `push_up.*` sang `app.exercises.push_up.*`.
- Cap nhat `BASE_DIR` trong cac module da move de van tro ve project root.
- Cap nhat backend FastAPI va Reflex state de dung namespace moi.
- Giu lai package `push_up/` cu voi compatibility wrappers de cac import cu nhu `push_up.exercise_registry` van hoat dong.
- Cap nhat `BACKEND_ARCHITECTURE.md` de phan anh trang thai moi.

### Kiem tra

- `python -m compileall app push_up reflex_frontend tests\test_fastapi_backend.py tests\test_exercise_registry.py`: OK.
- `python -m unittest tests.test_fastapi_backend tests.test_exercise_registry`: 8 tests OK.
- `python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py`: 8 passed.
- Kiem tra compatibility wrapper: `push_up.exercise_registry` va `app.exercises.push_up.exercise_registry` tro cung mot module.
- Kiem tra FastAPI: `/health` tra 200, `/exercises` tra 200.
- Kiem tra Reflex import: in ra `App`.

## Them auth cho frontend moi va Google login

Ngay: 2026-05-09

### Ly do

- User quyet dinh dung frontend moi trong `frontend/`, khong dung `reflex_frontend` nua.
- Frontend moi chua co dang nhap/dang ky trong khi backend da co API auth co ban.
- User muon them dang nhap Google va muon chuan bi huong nang cap database sang Firebase/Supabase.

### Thay doi backend

- Cap nhat `app/api/routes/auth.py`:
  - `/auth/login` tra session gom `user`, `access_token`, `token_type`.
  - `/auth/register` tra session sau khi tao user.
  - Them `/auth/google` de verify Google ID credential bang `google-auth`.
- Them `app/core/security.py` de tao/verify HMAC signed access token noi bo.
- Cap nhat `app/core/config.py` them:
  - `AI_COACH_AUTH_SECRET_KEY`
  - `GOOGLE_CLIENT_ID`
- Cap nhat `app/schemas/auth.py` them response session va Google auth payload.
- Cap nhat `app/exercises/push_up/auth_store.py`:
  - Migration runtime cho cac cot `email`, `display_name`, `avatar_url`, `auth_provider`, `google_sub`, `updated_at`.
  - Them flow tao/link user Google.
  - Giu login password hien co.
- Them dependency `google-auth` vao `requirements.txt`.
- Cap nhat `.env.example` voi Google Client ID va auth secret.

### Thay doi frontend

- Them auth provider:
  - `frontend/src/components/auth/AuthProvider.tsx`
- Them form auth:
  - `frontend/src/components/auth/AuthForm.tsx`
  - `frontend/src/components/auth/GoogleSignInButton.tsx`
- Them pages:
  - `frontend/src/app/login/page.tsx`
  - `frontend/src/app/register/page.tsx`
- Them Next.js proxy routes:
  - `frontend/src/app/api/auth/login/route.ts`
  - `frontend/src/app/api/auth/register/route.ts`
  - `frontend/src/app/api/auth/google/route.ts`
- Cap nhat `frontend/src/app/layout.tsx` de wrap app bang `AuthProvider`.
- Cap nhat `TopNavBar` va `SideNavBar` de hien user/logout hoac login/register.
- Cap nhat `AnalysisWorkspaceClient` de chan workspace phan tich video khi chua dang nhap.
- Cap nhat route handler `[jobId]/moments` theo kieu `params: Promise<...>` cua Next 16.
- Go `next/font/google` khoi layout de build khong phu thuoc network tai font Google.
- Sua mot so type `any` trong result components de lint khong con error.

### Tai lieu

- Tao `AUTH_FRONTEND_DATABASE.md`:
  - Mo ta auth backend/frontend.
  - Huong dan cau hinh Google login.
  - Phan tich SQLite hien tai.
  - Khuyen nghi Supabase cho giai doan scale database/auth.
- Cap nhat `README.md`:
  - Frontend chinh la `frontend/`.
  - `reflex_frontend/` la giao dien cu.
  - Them cach chay backend/frontend va bien moi truong auth.

### Kiem tra

- `python -m compileall app tests\test_fastapi_backend.py tests\test_exercise_registry.py`: OK.
- `python -m unittest tests.test_fastapi_backend tests.test_exercise_registry`: 8 tests OK.
- `python -m pytest tests\test_fastapi_backend.py tests\test_exercise_registry.py`: 8 passed.
- Test nhanh `/auth/register` va `/auth/login`: tra `user`, `access_token`, `token_type`.
- `npm install` trong `frontend/`: thanh cong.
- `python -m pip install google-auth>=2.29.0`: thanh cong.
- `npm run build` trong `frontend/`: thanh cong.
- `npm run lint` trong `frontend/`: 0 errors, con warning ve Material Symbols link va `<img>` artifact previews.

## Sua Google button bi khoang trong

Ngay: 2026-05-10

### Ly do

- User chay thu login page va thay Google button khong bao thieu cau hinh nhung cung khong hien button.
- Nguyen nhan kha nang cao: Google Identity Services script/co che render iframe khong chen button vao container, lam UI chi con khoang trong sau dong `OR`.

### Thay doi

- Cap nhat `frontend/src/components/auth/GoogleSignInButton.tsx`:
  - Theo doi trang thai Google script da san sang hay chua.
  - Kiem tra Google-rendered button co duoc chen vao container hay khong.
  - Them fallback button `CONTINUE WITH GOOGLE` luon hien thi neu Google-rendered button khong render.
  - Fallback button goi `google.accounts.id.prompt()` va hien ly do neu Google prompt khong hien thi duoc.

### Kiem tra

- `npm run build` trong `frontend/`: thanh cong.
- `npm run lint` trong `frontend/`: 0 errors, con cac warning cu ve font link va artifact `<img>`.

## Them fallback cho Google login khi GIS script khong load

Ngay: 2026-05-10

### Ly do

- User gui screenshot cho thay nut Google dung o trang thai `LOADING GOOGLE...`.
- Dieu nay cho thay browser chua load duoc `https://accounts.google.com/gsi/client`, nen `window.google` khong ton tai va nut fallback cu bi disabled.

### Thay doi

- Cap nhat backend `app/api/routes/auth.py`:
  - Them `/auth/google/access-token`.
  - Endpoint nay nhan Google access token, kiem tra tokeninfo/userinfo, verify audience/email, roi tao/link user Google.
- Cap nhat `app/schemas/auth.py` them `GoogleAccessTokenRequest`.
- Cap nhat frontend:
  - `GoogleSignInButton.tsx` khong con bi ket loading.
  - Neu GIS script load duoc, tiep tuc dung Google button/One Tap.
  - Neu GIS script khong load, nut se chuyen sang OAuth redirect flow.
  - Them `/auth/google/callback` de nhan access token tu Google redirect.
  - Them `/api/auth/google/access-token` proxy route.
  - AuthProvider co them `loginWithGoogleAccessToken`.
- Cap nhat `AUTH_FRONTEND_DATABASE.md`:
  - Huong dan them redirect URI `http://localhost:3000/auth/google/callback`.

### Luu y

- De fallback redirect hoat dong, Google OAuth client can co Authorized redirect URI:
  - `http://localhost:3000/auth/google/callback`
  - `http://127.0.0.1:3000/auth/google/callback`
