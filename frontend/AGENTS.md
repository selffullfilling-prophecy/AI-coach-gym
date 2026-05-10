Bạn đang làm trong repo AI Coach Gym, frontend hiện dùng Next.js.

Mục tiêu: sửa UI của trang Phân tích khi user chưa đăng nhập, đồng thời bổ sung cơ chế chọn ngôn ngữ cho toàn bộ giao diện: English và Tiếng Việt.

Hiện trạng:
- Khi chưa đăng nhập, page đang hiển thị card với text:
  "Đang tải phiên đăng nhập..."
- Điều này gây hiểu nhầm là app đang loading, trong khi thực tế user chưa đăng nhập nên không được dùng tính năng phân tích.
- Giao diện hiện chưa có lựa chọn ngôn ngữ rõ ràng.

YÊU CẦU CHÍNH:
1. Sửa trạng thái chưa đăng nhập ở trang Phân tích.
2. Thêm tính năng chọn ngôn ngữ giao diện:
   - Tiếng Việt
   - English
3. User có thể đổi ngôn ngữ trực tiếp trên giao diện.
4. Lựa chọn ngôn ngữ phải được lưu lại, ví dụ localStorage, để reload page vẫn giữ ngôn ngữ đã chọn.
5. Không đổi backend.
6. Không đổi auth API.
7. Không đổi analyze/upload API.
8. Không làm mất flow phân tích hiện tại.
9. Không hardcode text rải rác nữa nếu có thể; nên gom text vào một dictionary i18n đơn giản.

==================================================
PHẦN 1: SỬA TRANG PHÂN TÍCH KHI CHƯA ĐĂNG NHẬP
==================================================

Tìm component/page đang render dòng:
"Đang tải phiên đăng nhập..."
hoặc logic tương đương khi auth chưa sẵn sàng/chưa login.

Cần phân biệt rõ 2 trạng thái:

A. Auth thật sự đang loading/checking session:
- Có thể hiển thị:
  VI: "Đang kiểm tra phiên đăng nhập..."
  EN: "Checking your sign-in session..."

B. Auth đã check xong và user chưa login:
- Phải hiển thị card yêu cầu đăng nhập.

Text tiếng Việt:
Title:
"Hãy đăng nhập để sử dụng tính năng phân tích"

Description:
"Bạn cần đăng nhập trước khi tải video và nhận kết quả phân tích từ AI Coach."

Buttons:
- "Đăng nhập"
- "Đăng ký"

Text tiếng Anh:
Title:
"Please sign in to use workout analysis"

Description:
"You need to sign in before uploading a video and receiving AI Coach analysis results."

Buttons:
- "Sign in"
- "Sign up"

Pseudo logic:

if authLoading:
    show loading state based on current language
else if !user:
    show login required card based on current language
else:
    show analyze page normally

Giao diện login-required card:
- Card trắng, bo góc lớn, căn giữa page.
- Có icon lock/shield/user.
- Heading nổi bật.
- Text phụ màu xám.
- Primary button: đăng nhập/sign in.
- Secondary button: đăng ký/sign up.
- Không hiển thị "Đang tải phiên đăng nhập..." kéo dài khi user chưa đăng nhập.

==================================================
PHẦN 2: THÊM CHỌN NGÔN NGỮ ENGLISH / TIẾNG VIỆT
==================================================

Thêm language switcher vào navbar hoặc góc phải của layout.

UI đề xuất:
- Button/dropdown nhỏ:
  - "VI"
  - "EN"
hoặc:
  - "Tiếng Việt"
  - "English"

Vị trí:
- Navbar, gần nút Đăng nhập/Đăng ký.
- Không làm vỡ layout mobile.

Yêu cầu behavior:
1. Default language có thể là Vietnamese nếu chưa có localStorage.
2. Khi user chọn English:
   - Lưu vào localStorage, ví dụ key: "ai-coach-language"
   - Toàn bộ text UI đổi sang English.
3. Khi user chọn Tiếng Việt:
   - Lưu vào localStorage.
   - Toàn bộ text UI đổi sang Vietnamese.
4. Khi reload page:
   - Đọc localStorage và giữ language cũ.
5. Không cần đổi route dạng /vi hoặc /en nếu project hiện chưa có i18n routing.
6. Không cần cài next-intl nếu project nhỏ; ưu tiên dictionary đơn giản để tránh phá cấu trúc hiện tại.

==================================================
PHẦN 3: CÁCH IMPLEMENT I18N ĐƠN GIẢN
==================================================

Nếu project chưa có i18n, tạo một giải pháp nhẹ:

Có thể tạo file:
src/lib/i18n.ts
hoặc:
frontend/src/lib/i18n.ts
tùy cấu trúc project hiện tại.

Ví dụ structure:

export type Language = "vi" | "en";

export const translations = {
  vi: {
    nav: {
      home: "Trang chủ",
      analyze: "Phân tích",
      login: "Đăng nhập",
      register: "Đăng ký",
      logout: "Đăng xuất",
    },
    auth: {
      checkingSession: "Đang kiểm tra phiên đăng nhập...",
      loginRequiredTitle: "Hãy đăng nhập để sử dụng tính năng phân tích",
      loginRequiredDescription:
        "Bạn cần đăng nhập trước khi tải video và nhận kết quả phân tích từ AI Coach.",
      signIn: "Đăng nhập",
      signUp: "Đăng ký",
    },
    analyze: {
      title: "Phân tích bài tập",
      subtitle:
        "Upload video để AI Coach nhận diện tư thế, chấm điểm từng rep và chỉ ra lỗi kỹ thuật.",
      uploadVideo: "Tải video lên",
      analyzeVideo: "Phân tích video",
      analyzing: "Đang phân tích video",
      progressMicrocopy:
        "AI Coach đang phân tích chuyển động vai, hông và tay của bạn.",
    },
    common: {
      language: "Ngôn ngữ",
      vietnamese: "Tiếng Việt",
      english: "English",
    },
  },
  en: {
    nav: {
      home: "Home",
      analyze: "Analyze",
      login: "Sign in",
      register: "Sign up",
      logout: "Sign out",
    },
    auth: {
      checkingSession: "Checking your sign-in session...",
      loginRequiredTitle: "Please sign in to use workout analysis",
      loginRequiredDescription:
        "You need to sign in before uploading a video and receiving AI Coach analysis results.",
      signIn: "Sign in",
      signUp: "Sign up",
    },
    analyze: {
      title: "Workout Analysis",
      subtitle:
        "Upload your video so AI Coach can detect your pose, score each rep, and highlight form issues.",
      uploadVideo: "Upload video",
      analyzeVideo: "Analyze video",
      analyzing: "Analyzing your video",
      progressMicrocopy:
        "AI Coach is analyzing your shoulder, hip, and arm movement.",
    },
    common: {
      language: "Language",
      vietnamese: "Tiếng Việt",
      english: "English",
    },
  },
};

Tạo hook:
useLanguage()

Yêu cầu hook:
- state language: "vi" | "en"
- đọc localStorage khi component mount
- setLanguage lưu vào localStorage
- trả về:
  - language
  - setLanguage
  - t hoặc translations[language]

Ví dụ ý tưởng:

const LANGUAGE_STORAGE_KEY = "ai-coach-language";

function useLanguage() {
  const [language, setLanguageState] = useState<Language>("vi");

  useEffect(() => {
    const saved = localStorage.getItem(LANGUAGE_STORAGE_KEY);
    if (saved === "vi" || saved === "en") {
      setLanguageState(saved);
    }
  }, []);

  const setLanguage = (next: Language) => {
    setLanguageState(next);
    localStorage.setItem(LANGUAGE_STORAGE_KEY, next);
  };

  return {
    language,
    setLanguage,
    t: translations[language],
  };
}

Nếu app đã có global provider/context:
- Tích hợp vào provider hiện có.

Nếu chưa có:
- Có thể tạo LanguageProvider bằng React Context để tránh truyền props quá sâu.
- Hoặc nếu project nhỏ, dùng hook ở Layout/Navbar và các page chính.

Ưu tiên dùng Context nếu nhiều component cần text.

==================================================
PHẦN 4: LANGUAGE SWITCHER COMPONENT
==================================================

Tạo component:
LanguageSwitcher

Yêu cầu:
- Hiển thị rõ ngôn ngữ hiện tại.
- Click đổi giữa VI/EN hoặc dropdown.
- Style nhỏ gọn, phù hợp navbar.
- Không ảnh hưởng nút login/register.

UI gợi ý:

[VI | EN]

Khi current language = vi:
- VI active
- EN inactive

Khi current language = en:
- EN active
- VI inactive

Nếu dùng Tailwind:
- Active: bg-green-600 text-white
- Inactive: bg-white text-slate-600 border

==================================================
PHẦN 5: ÁP DỤNG TRANSLATION VÀO CÁC TEXT CHÍNH
==================================================

Ít nhất phải áp dụng i18n cho các phần sau:

Navbar:
- Trang chủ / Home
- Phân tích / Analyze
- Đăng nhập / Sign in
- Đăng ký / Sign up
- Đăng xuất / Sign out nếu có

Analyze page:
- Loading auth text
- Login required card
- Analyze page title/subtitle
- Upload/analyze button nếu có
- Progress title/microcopy nếu có
- Error card title nếu có

Home page nếu có:
- Hero title
- Hero description
- CTA chính/phụ
- Benefit section text nếu dễ sửa

Không nhất thiết dịch 100% toàn bộ app trong một commit nếu quá lớn, nhưng các page chính phải đổi được rõ ràng:
- Navbar
- Home
- Analyze unauthenticated state
- Analyze authenticated state
- Progress/loading card

==================================================
PHẦN 6: KHÔNG ĐƯỢC LÀM
==================================================

Không được:
- Đổi backend.
- Đổi API contract.
- Đổi endpoint auth/analyze.
- Đổi cách upload video hoạt động.
- Làm mất trạng thái đã đăng nhập.
- Hardcode language chỉ ở một component rồi bỏ sót navbar.
- Hiển thị lẫn tiếng Anh và tiếng Việt trong cùng một trạng thái, trừ tên riêng "AI Coach Gym".
- Dùng Google Translate tự động.
- Cài thư viện i18n nặng nếu không cần.
- Làm language switch reload toàn bộ page nếu có thể tránh được.
- Tạo route /en, /vi nếu project không có i18n routing hiện tại.

==================================================
PHẦN 7: VALIDATION
==================================================

Sau khi sửa, chạy đúng package manager của frontend.

Đọc package.json trước.
Nếu dùng npm:
- npm run lint
- npm run build

Nếu dùng pnpm:
- pnpm lint
- pnpm build

Kiểm tra thủ công:
1. Mở app khi chưa đăng nhập.
2. Vào trang Phân tích.
3. Nếu auth đang check: hiển thị loading ngắn đúng ngôn ngữ.
4. Nếu chưa login: hiển thị card:
   VI: "Hãy đăng nhập để sử dụng tính năng phân tích"
   EN: "Please sign in to use workout analysis"
5. Bấm Đăng nhập/Sign in đi đúng trang login.
6. Bấm Đăng ký/Sign up đi đúng trang register.
7. Chọn EN trên navbar:
   - Navbar đổi sang English.
   - Login required card đổi sang English.
   - Progress/loading text đổi sang English.
8. Chọn VI:
   - Navbar đổi lại tiếng Việt.
   - Login required card đổi lại tiếng Việt.
9. Reload page:
   - Ngôn ngữ đã chọn vẫn được giữ.
10. Đăng nhập xong:
   - Trang phân tích vẫn hoạt động.
   - Upload video vẫn hoạt động.
   - Analyze vẫn gọi đúng backend.
   - Progress/result không bị lỗi.

KẾT QUẢ MONG MUỐN:
- User chưa đăng nhập không còn thấy "Đang tải phiên đăng nhập..." kéo dài.
- User thấy thông báo rõ ràng yêu cầu đăng nhập.
- Giao diện hỗ trợ 2 ngôn ngữ: Tiếng Việt và English.
- User đổi ngôn ngữ được ngay trên navbar.
- Lựa chọn ngôn ngữ được lưu lại sau reload.
- Backend và flow phân tích hiện tại không bị ảnh hưởng.