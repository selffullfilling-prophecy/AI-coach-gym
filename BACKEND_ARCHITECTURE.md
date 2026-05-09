# Backend Architecture

Tai lieu nay mo ta cach backend FastAPI cua du an dang hoat dong, cac diem can luu y khi mo rong core bai tap, va goi y cach tach frontend rieng trong folder `web/`.

## Tong Quan

Backend hien tai nam trong folder `app/` va duoc chay bang:

```bash
uvicorn app.api.main:app --reload --host 127.0.0.1 --port 8000
```

FastAPI backend chi phu trach API, upload video, xu ly job phan tich va tra ket qua cho giao dien. Giao dien Reflex hien tai chay rieng o port khac, thuong la `http://localhost:3000`, va goi API ve backend qua bien moi truong `AI_COACH_API_BASE_URL`.

Luong hoat dong chinh:

1. User dang nhap hoac dang ky tu giao dien.
2. Frontend gui video va loai bai tap len `POST /analyses`.
3. Backend luu file upload vao thu muc upload.
4. Backend tao job phan tich trong bo nho tam thoi.
5. FastAPI chay phan tich trong background task.
6. Frontend poll `GET /analyses/{job_id}` de lay trang thai va ket qua.
7. Ket qua tra ve gom diem so, feedback, rep count, artifact URL va cac du lieu lien quan den bai tap.

## Entry Point

File khoi dong backend:

```text
app/api/main.py
```

File nay co cac nhiem vu:

- Tao instance `FastAPI`.
- Goi `bootstrap_application()` de tao thu muc upload va khoi tao du lieu can thiet.
- Cau hinh CORS de frontend co the goi API tu domain khac.
- Include cac router API.
- Mount thu muc upload vao URL `/uploads`.

Backend hien tai khong render giao dien tai `/`, nen khi mo `http://127.0.0.1:8000/` se thay `404 Not Found`. Day la hanh vi dung neu backend chi la API. Endpoint can kiem tra backend dang song la:

```text
GET /health
```

## Cau Hinh

File cau hinh chinh:

```text
app/core/config.py
```

Backend doc cau hinh tu `.env` va co cac gia tri quan trong:

- `AI_COACH_UPLOAD_DIR`: noi luu video upload va artifact phan tich.
- `AI_COACH_CORS_ORIGINS`: danh sach frontend origin duoc phep goi API.
- `AI_COACH_API_BASE_URL`: bien frontend dung de biet backend dang chay o dau.

Neu tach frontend rieng, can dam bao origin cua frontend, vi du `http://localhost:3000`, nam trong `AI_COACH_CORS_ORIGINS`.

## Router API

Backend hien tai chia endpoint theo router trong:

```text
app/api/routes/
```

Cac nhom API chinh:

- `health.py`: kiem tra trang thai backend.
- `auth.py`: dang nhap va dang ky.
- `exercises.py`: danh sach bai tap va API admin de them bai tap.
- `templates.py`: API template, phuc vu logic lien quan den bai tap co mau chuan.
- `analyses.py`: upload video, tao job phan tich, lay ket qua job va refresh moment cho taekwondo.

## Auth Va Phan Quyen

Backend co API:

```text
POST /auth/login
POST /auth/register
```

Dang ky mac dinh tao user role `user`. Quyen `admin` khong nen duoc cap truc tiep tu payload dang ky public.

Mot so endpoint quan tri yeu cau header:

```text
X-AI-Coach-Role: admin
```

Vi du:

```text
POST /exercises
POST /templates
```

Trong giai doan hien tai, co che phan quyen con don gian. Khi dua vao production, nen thay bang JWT/session token va dependency FastAPI de xac thuc user that su.

## Phan Tich Video

Router phan tich nam tai:

```text
app/api/routes/analyses.py
```

Endpoint tao job:

```text
POST /analyses
```

Payload gom:

- `file`: video upload.
- `exercise`: loai bai tap, hien tai co `pushup` va `taekwondo`.
- `template_id`: tuy chon, dung cho push-up template.
- `save_artifacts`: co luu anh/video artifact hay khong.
- `enable_vlm_feedback`: co bat feedback nang cao hay khong.

Sau khi nhan request, backend:

1. Luu file video bang service `app/services/files.py`.
2. Tao job trong `AnalysisJobStore`.
3. Dua viec phan tich vao `BackgroundTasks`.
4. Tra ve `job_id` cho frontend.

Frontend khong cho ket qua ngay lap tuc, ma poll:

```text
GET /analyses/{job_id}
```

Trang thai job co the la:

- `queued`
- `running`
- `succeeded`
- `failed`

## Job Store

File xu ly job:

```text
app/services/analysis_jobs.py
```

Hien tai job duoc luu trong memory cua process FastAPI. Cach nay don gian va phu hop giai doan local/dev, nhung co gioi han:

- Restart server se mat job.
- Khong phu hop khi chay nhieu worker/process.
- Khong co hang doi that su neu tai xu ly lon.

Khi can scale, nen thay bang:

- Database de luu job metadata.
- Redis/RQ, Celery, Dramatiq hoac FastAPI background worker rieng de xu ly video.
- Object storage hoac thu muc artifact co quan ly vong doi file.

## Artifact Va Upload

Video upload va ket qua phan tich duoc luu vao upload directory, sau do expose qua:

```text
/uploads
```

Vi du artifact co the duoc frontend hien thi bang URL:

```text
http://127.0.0.1:8000/uploads/<relative-path>
```

Logic chuan hoa artifact URL nam trong backend va frontend client de giao dien co the hien thi anh/video ket qua.

## Core Bai Tap Hien Tai

Core push-up da duoc dua vao trong backend app:

```text
app/exercises/push_up/
```

Backend va frontend hien goi push-up qua namespace moi:

```text
app.exercises.push_up
```

Package cu `push_up/` van duoc giu lai nhu mot compatibility layer de cac import cu chua bi vo ngay.

Taekwondo hien van nam o package rieng:

```text
taekwondo/
```

Trong `app/services/analysis_jobs.py`, backend lazy import cac ham:

- `app.exercises.push_up.analysis_service.analyze_pushup`
- `taekwondo.analysis_service.analyze_taekwondo`
- `taekwondo.analysis_service.render_taekwondo_moments`

Lazy import giup frontend/backend khoi dong nhe hon va chi nap cac dependency nang nhu OpenCV/MediaPipe khi that su can phan tich.

## Co Nen Dua Core Push-Up, Taekwondo Vao Folder App Khong?

Co. Neu muc tieu la source gon hon, de scale hon, thi nen dua core bai tap vao trong `app/`. Cach nay hop ly vi backend FastAPI la runtime chinh cua logic phan tich.

Goi y cau truc:

```text
app/
  api/
    routes/
  core/
    config.py
    security.py
  services/
    analysis_jobs.py
    files.py
  exercises/
    base.py
    registry.py
    push_up/
      analyzer.py
      schemas.py
      rules.py
      artifacts.py
    taekwondo/
      analyzer.py
      schemas.py
      rules.py
      artifacts.py
    common/
      pose.py
      video.py
      scoring.py
```

Loi ich:

- Tat ca business logic backend nam duoi mot namespace `app`.
- De tao registry cho nhieu bai tap sau nay.
- Moi bai tap co module rieng, tranh de logic push-up va taekwondo lan vao nhau.
- De viet test theo tung bai tap.
- De thay doi API ma khong phai sua nhieu import rai rac.

Nen di chuyen theo tung buoc:

1. Tao interface chung cho bai tap, vi du `ExerciseAnalyzer`.
2. Tao `app/exercises/registry.py` de map `exercise_id` sang analyzer.
3. Push-up da duoc move vao `app/exercises/push_up/`.
4. Package `push_up/` cu dang dong vai tro compatibility wrapper.
5. Move taekwondo vao `app/exercises/taekwondo/`.
6. Cap nhat test va API de chi goi qua registry.
7. Xoa wrapper cu khi khong con import nao dung package cu.

Khong nen move tat ca cung luc neu chua co test day du, vi core video/pose thuong co nhieu dependency va path artifact de gay loi.

## Co Nen Dat Giao Dien Moi O Folder Web Khong?

Co. Neu ban se dung giao dien khac, dat frontend rieng trong folder `web/` la hop ly va sach hon so voi de trong `app/`.

Cau truc khuyen nghi:

```text
app/          # FastAPI backend
web/          # Frontend rieng: React, Next.js, Vue, Svelte...
tests/        # Backend tests
scripts/      # Script setup, migration, tooling
data/         # Du lieu mau neu can
README.md
```

Ly do nen dung `web/`:

- Tach ro backend Python va frontend JavaScript/TypeScript.
- Frontend co package manager, build pipeline va dependency rieng.
- De deploy rieng: backend len API server, frontend len static hosting/CDN.
- De thay Reflex bang React/Next/Vue ma khong lam roi folder `app/`.

Trong dev, co the chay:

```bash
uvicorn app.api.main:app --reload --port 8000
npm run dev --prefix web
```

Frontend goi API qua:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

hoac bien tuong duong tuy framework.

Neu frontend chi la static HTML/CSS/JS rat nho va muon FastAPI serve truc tiep, co the dat trong `app/web/`. Tuy nhien voi du an can dang nhap, phan quyen, upload video, xem ket qua va mo rong man hinh admin, folder root `web/` se phu hop hon.

## Kien Truc De Mo Rong Tiep

Huong scale nen nham toi:

```text
app/
  api/
    dependencies.py
    routes/
  core/
    config.py
    security.py
  db/
    models.py
    session.py
    repositories/
  exercises/
    base.py
    registry.py
    push_up/
    taekwondo/
  services/
    analysis_jobs.py
    storage.py
    auth.py
  workers/
    analysis_worker.py
web/
```

Cac nang cap nen lam sau:

- Dung JWT hoac session auth thay cho header role don gian.
- Dung database cho user, exercise, template va analysis job.
- Dua job phan tich video sang worker queue khi file lon hoac nhieu user.
- Tao interface chung cho moi bai tap de them bai moi khong can sua router nhieu.
- Tach storage service de sau nay doi tu local disk sang S3/GCS de hon.
- Viet test cho tung analyzer va API contract.

## Ket Luan

Dat core push-up, taekwondo va cac bai tap sau nay vao `app/exercises/` la huong nen lam neu backend FastAPI la trung tam xu ly. Dat giao dien moi vao `web/` cung hop ly, dac biet neu ban muon thay Reflex bang frontend hien dai hon. Cau truc tot nhat cho giai doan tiep theo la backend trong `app/`, frontend trong `web/`, va hai phan giao tiep voi nhau qua REST API cua FastAPI.
