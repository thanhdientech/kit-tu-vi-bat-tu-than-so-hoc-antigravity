# Checklist Kiểm Toán Đối Kháng — Adversarial Verification (Red-Team QA)

> **Phạm vi áp dụng:** Team 1 (`qa-code-tester`) & Team 10 (`sec-vulnerability-auditor`) — áp dụng cho mọi dự án Web, WordPress/WooCommerce, REST API, FastAPI, Node.js/Next.js, Python & ERP.
> **Nguồn chắt lọc (Upstream):** [GoogleCloudPlatform/devrel-demos — `other/modernizing-expressjs/.agents/skills/adversarial-verification`](https://github.com/GoogleCloudPlatform/devrel-demos/tree/main/other/modernizing-expressjs/.agents/skills/adversarial-verification) *(License: Apache-2.0, chuẩn hóa cho Antigravity × Javis)*.
> **Biên giới pháp lý:** Chỉ thực hiện kiểm thử trên mã nguồn, staging hoặc môi trường thuộc phạm vi dự án được người dùng cho phép. Tuyệt đối che dấu mọi bí mật thật khi lập báo cáo.

---

## Mục Tiêu Kiểm Toán Đối Kháng
Không dừng lại ở "happy path" (luồng chạy thuận). Đóng vai **"Kẻ kiểm thử đối kháng (Adversary)"** chủ động tìm điểm gãy về **phân quyền, validate dữ liệu, toàn vẹn dữ liệu bẩn và trạng thái biên UI/UX** mà unit test thông thường dễ bỏ lọt.

---

## Quy Trình 5 Bước Bắt Buộc

### Bước 1. Thử Xuyên Thủng Xác Thực & Phân Quyền (`Authorization & Privilege Probes`)
- **Truy cập không đăng nhập (`Unauthenticated Access`):** Gửi trực tiếp request `POST / PUT / PATCH / DELETE` (hoặc WP-AJAX / REST action ghi dữ liệu) khi không có session/cookie/token → bắt buộc bị chặn `401 Unauthorized` hoặc `403 Forbidden`.
- **Leo thang đặc quyền dọc (`Vertical Privilege Escalation`):** Dùng tài khoản người dùng thường (`Subscriber` / `Customer` / `User`) gọi các endpoint quản trị (`Admin` / sửa cấu hình SMTP, Chatbot, sản phẩm, user) → bắt buộc kiểm tra đúng capability/role (`current_user_can('manage_options')`, RBAC middleware) và trả `403`.
- **Leo thang đặc quyền ngang (`Horizontal Privilege Escalation — IDOR`):** Dùng tài khoản User A thử xem, sửa hoặc xóa tài nguyên (Đơn hàng, Hồ sơ, Bài viết, Lead) thuộc sở hữu của User B bằng cách đổi `id` trong URL/body → bắt buộc có **Ownership Guard** chặn triệt để.
- **Chống CSRF / Nonce:** Mọi form/action thay đổi trạng thái bắt buộc kiểm tra CSRF token / `wp_verify_nonce()` hợp lệ.

### Bước 2. Kiểm Thử Áp Lực Validate Dữ Liệu (`Validation Stress-Testing`)
- **Biên Schema (`Schema Boundaries`):** Gửi chuỗi rỗng cho trường bắt buộc, vượt độ dài tối đa, số âm cho giá/số lượng, sai định dạng email/SĐT/ID không phải số.
- **Payload dị dạng (`Malformed Payloads`):** Gửi JSON lỗi cú pháp, payload quá lớn, sai kiểu dữ liệu (gửi mảng/object vào trường chuỗi), ký tự đặc biệt (`<script>`, `' OR 1=1--`, `../`).
- **Phản hồi nhất quán & không lộ dấu vết:** Lỗi validate phải trả đúng mã `400 Bad Request` hoặc `422 Unprocessable Entity` rõ ràng, **tuyệt đối không trả `500` kèm stack trace, câu SQL hay đường dẫn file máy chủ**.

### Bước 3. Soi Toàn Vẹn Dữ Liệu & "Dữ Liệu Bẩn" (`Data Integrity & Dirty Data Scrutiny`)
- **Bản ghi cũ / thiếu trường (`Legacy / Missing Fields`):** Thử nạp/đọc bản ghi cũ thiếu trường tùy chọn (vd: thiếu `email`, `avatar`, `meta_key`) để đảm bảo code xử lý êm (fallback an toàn, không `NullPointer` / PHP `Fatal error` / `TypeError`).
- **Chuỗi tiếng Việt & Unicode:** Kiểm tra dấu tiếng Việt (NFC vs NFD), ký tự emoji, dấu nháy đơn/kép khi lưu DB, xuất CSV (`utf-8-sig`) và render HTML (chống vỡ layout & chống XSS).
- **Trùng lặp & Race Condition:** Thử gửi 2 lần liên tiếp (double-click đặt hàng / gửi form / thanh toán) để kiểm tra chống tạo đơn trùng hoặc trừ tồn kho sai.

### Bước 4. Khám Phá Tình Huống Biên Giao Diện (`UI/UX Edge Case Exploration`)
- Trạng thái rỗng (0 sản phẩm, kết quả tìm kiếm rỗng, giỏ hàng trống).
- Hết phiên đăng nhập giữa chừng (session timeout → redirect sạch về trang đăng nhập, không treo spinner vô hạn).
- Tải lại trang (`F5`) giữa luồng form / checkout; kiểm tra hiển thị trên màn hình hẹp Mobile (`375–390px`).

### Bước 5. Báo Cáo Kiểm Toán Đối Kháng (`Adversarial Audit Report`)
Xuất bảng phát hiện rõ mức độ `Critical / High / Medium / Low` để Worker sửa trước khi ký duyệt:

| Mức độ | Hạng mục (Auth / IDOR / Validation / Dirty Data / UI) | Endpoint / File & Dòng | Bằng chứng tái hiện an toàn (HTTP / Log) | Cách vá cụ thể |
| :--- | :--- | :--- | :--- | :--- |
| `Critical / High / ...` | ... | `path/file:line` | Request/Response thật (đã che secret) | Hướng dẫn sửa chuẩn |

- **Điều kiện PASS:** `0 Critical`, `0 High` (đặc biệt `0` lỗi Unauthenticated write / Escalation / IDOR / lộ secret).
