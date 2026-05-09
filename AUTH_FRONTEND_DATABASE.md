# Frontend Auth And Database Plan

Tai lieu nay mo ta trang thai dang nhap/dang ky cua backend, cach frontend moi trong `frontend/` dang ket noi auth, cach bat Google login, va huong nang cap database sang Supabase/Firebase.

## Ket Luan Nhanh

Backend da co dang nhap va dang ky tu truoc qua:

```text
POST /auth/login
POST /auth/register
```

Trong lan cap nhat nay, backend da duoc nang cap them:

- Login/register tra ve session token.
- User schema co them `email`, `display_name`, `avatar_url`, `auth_provider`, `google_sub`.
- Them Google login endpoint:

```text
POST /auth/google
```

Frontend moi trong `frontend/` da co:

- Trang `/login`.
- Trang `/register`.
- Nut Google sign-in.
- Auth provider luu session vao `localStorage`.
- Nav hien user/logout neu da dang nhap.
- Workspace phan tich video bi chan neu chua dang nhap.

## Luong Dang Nhap Thuong

Frontend goi Next.js proxy:

```text
POST /api/auth/login
POST /api/auth/register
```

Proxy trong `frontend/src/app/api/auth/*` se forward request sang FastAPI:

```text
POST http://127.0.0.1:8000/auth/login
POST http://127.0.0.1:8000/auth/register
```

Backend tra ve:

```json
{
  "user": {
    "username": "athlete01",
    "role": "user",
    "email": "",
    "display_name": "athlete01",
    "avatar_url": "",
    "auth_provider": "password"
  },
  "access_token": "...",
  "token_type": "bearer"
}
```

Frontend luu object nay vao:

```text
localStorage["aicoaching.auth.session"]
```

## Luong Google Login

Frontend uu tien dung Google Identity Services script:

```text
https://accounts.google.com/gsi/client
```

Google tra ve ID credential cho browser. Frontend gui credential do ve:

```text
POST /api/auth/google
```

Next.js proxy tiep tuc forward sang:

```text
POST /auth/google
```

Backend xac thuc credential bang `google-auth`, kiem tra:

- Token hop le.
- Audience khop `GOOGLE_CLIENT_ID`.
- Email da duoc Google verify.

Neu hop le, backend tao user moi hoac link voi user da co cung email.

Neu browser/mang/extension chan Google Identity Services script, nut Google se dung fallback OAuth redirect:

```text
GET https://accounts.google.com/o/oauth2/v2/auth
```

Google redirect ve frontend:

```text
http://localhost:3000/auth/google/callback
```

Frontend lay `access_token` trong URL fragment va gui ve:

```text
POST /api/auth/google/access-token
```

Next.js proxy tiep tuc forward sang:

```text
POST /auth/google/access-token
```

Backend goi Google tokeninfo/userinfo de kiem tra token va tao/link user.

## Bien Moi Truong Can Cau Hinh

File `.env.example` da bo sung:

```env
AI_COACH_AUTH_SECRET_KEY=change-this-long-random-secret
GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
```

Can dat cung mot Google OAuth Client ID cho:

- `GOOGLE_CLIENT_ID`: backend dung de verify token.
- `NEXT_PUBLIC_GOOGLE_CLIENT_ID`: frontend dung de render Google button.

Khi tao OAuth Client trong Google Cloud Console, them JavaScript origin:

```text
http://localhost:3000
http://127.0.0.1:3000
```

Them Authorized redirect URIs cho fallback redirect:

```text
http://localhost:3000/auth/google/callback
http://127.0.0.1:3000/auth/google/callback
```

Neu deploy production thi them domain production cua frontend, ca origin va callback URI.

## Database Hien Tai

Database hien tai van la SQLite:

```text
data/app.db
```

Bang `users` da duoc nang cap bang migration runtime trong:

```text
app/exercises/push_up/auth_store.py
```

Schema user hien tai gom:

- `id`
- `username`
- `password_hash`
- `role`
- `created_at`
- `email`
- `display_name`
- `avatar_url`
- `auth_provider`
- `google_sub`
- `updated_at`

SQLite van phu hop cho local/dev va demo nho. Tuy nhien neu app co nhieu user, luu lich su phan tich, admin dashboard, reset password, OAuth nhieu provider, thi nen nang len managed database/auth provider.

## Supabase Hay Firebase?

Khuyen nghi cho du an nay: Supabase.

Ly do:

- Supabase dung PostgreSQL, hop voi backend FastAPI va data quan he.
- De query lich su phan tich, bai tap, template, role, artifact metadata.
- Co Supabase Auth ho tro email/password va Google OAuth.
- Co Row Level Security neu sau nay frontend truy cap truc tiep mot so bang.
- De migrate tu SQLite sang PostgreSQL hon Firebase neu data co quan he ro.

Firebase cung dung duoc neu muc tieu la:

- App mobile-first.
- Realtime sync nhieu.
- Muon Auth nhanh va dung Firestore document model.

Nhung voi du an video analysis, job, artifact, exercise templates, admin/user role, PostgreSQL/Supabase se gon va de bao tri hon.

## Huong Nang Cap Database Khuyen Nghi

Giai doan 1, hien tai:

- Giu SQLite.
- Co login/register/Google.
- Chua dua external credentials vao code.

Giai doan 2:

- Tao package rieng:

```text
app/db/
  session.py
  models.py
  repositories/
    users.py
    analysis_jobs.py
    exercises.py
```

- Dua logic user ra khoi `app/exercises/push_up/auth_store.py` vi auth khong nen thuoc core push-up.
- Dung SQLAlchemy hoac SQLModel.
- Viet migration bang Alembic.

Giai doan 3:

- Dung Supabase PostgreSQL.
- Chuyen `DATABASE_URL` sang Supabase connection string.
- Neu muon dung Supabase Auth hoan toan, backend se verify Supabase JWT thay vi tu tao token.

Giai doan 4:

- Luu analysis job vao database.
- Luu artifact metadata.
- Luu lich su phan tich theo user.
- Them bang admin-managed exercises/templates.

## De Xuat Cau Truc Sau Khi Tach Database

```text
app/
  api/
    routes/
      auth.py
      analyses.py
      exercises.py
  core/
    config.py
    security.py
  db/
    session.py
    models.py
    repositories/
      users.py
      exercises.py
      templates.py
      analysis_jobs.py
  exercises/
    push_up/
    taekwondo/
  services/
    analysis_jobs.py
    files.py
frontend/
  src/
    app/
      login/
      register/
      analysis/
    components/
      auth/
```

## File Da Them Hoac Sua Cho Frontend Auth

Backend:

- `app/api/routes/auth.py`
- `app/schemas/auth.py`
- `app/core/security.py`
- `app/core/config.py`
- `app/exercises/push_up/auth_store.py`

Frontend:

- `frontend/src/components/auth/AuthProvider.tsx`
- `frontend/src/components/auth/AuthForm.tsx`
- `frontend/src/components/auth/GoogleSignInButton.tsx`
- `frontend/src/app/login/page.tsx`
- `frontend/src/app/register/page.tsx`
- `frontend/src/app/api/auth/login/route.ts`
- `frontend/src/app/api/auth/register/route.ts`
- `frontend/src/app/api/auth/google/route.ts`
- `frontend/src/components/AnalysisWorkspaceClient.tsx`
- `frontend/src/components/layout/TopNavBar.tsx`
- `frontend/src/components/layout/SideNavBar.tsx`

## Cach Chay

Backend:

```powershell
cd C:\Users\Admin\Documents\A20-App-032
uvicorn app.api.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd C:\Users\Admin\Documents\A20-App-032\frontend
npm run dev
```

Mo:

```text
http://localhost:3000/login
http://localhost:3000/register
http://localhost:3000/analysis
```

## Luu Y Bao Mat

- `AI_COACH_AUTH_SECRET_KEY` phai la chuoi random dai khi deploy.
- Khong commit real Google client secret vao Git.
- Google Identity Services chi can OAuth Client ID tren frontend, khong can client secret cho luong ID token.
- Fallback OAuth redirect hien dung access token frontend va backend kiem tra tokeninfo/userinfo; day la phuong an dev/local de tranh loi GIS script bi chan.
- Token hien tai la HMAC signed token noi bo, du cho dev. Khi len Supabase/Firebase Auth, nen verify JWT cua provider thay vi tu quan ly token.
