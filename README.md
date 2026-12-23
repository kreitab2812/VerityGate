# TicketFaceRecognition

Hệ thống check-in sự kiện bằng nhận diện khuôn mặt. Người quản trị đăng ký khách và mã vé. Tại cổng, Kiosk yêu cầu chớp mắt rồi gửi một ảnh để API tìm vé, ghi lịch sử và từ chối vé đã sử dụng.

**Bài tập lớn môn Thực hành phát triển hệ thống trí tuệ nhân tạo** · AIT3004_4 · Học kỳ 2, 2025–2026 · Trường Đại học Công nghệ, ĐHQG Hà Nội (UET–VNU)

- **Sinh viên** Đinh Mạnh Cường · 24022274 · Phát triển giao diện, API, luồng AI và hạ tầng
- **Giảng viên hướng dẫn** ThS. Nguyễn Hải Toàn, CN. Hoàng Phi Hùng, CN. Long Trí Thái Sơn

[Kiến trúc và luồng AI](docs/architecture.md) · [REST và WebSocket](docs/api_contract.md) · [Kết quả rà soát và giới hạn](docs/review.md)

## Chạy bản demo

Cần Docker Compose v2, webcam và Internet để tải image, trọng số DeepFace và mô hình trình duyệt. Chạy từ thư mục gốc trên máy thử nghiệm riêng. Chỉ dùng dữ liệu được phép sử dụng. Đăng nhập Admin hiện chỉ kiểm tra trong React và API chưa phân quyền.

```bash
test -f .env || cp .env.example .env
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs -f backend_api ai_worker
```

API chạy `alembic upgrade head` trước khi mở Uvicorn. Đợi API khởi động xong và worker kết nối Qdrant, RabbitMQ trước khi đăng ký khách. Bấm Ctrl+C để thoát chế độ xem log.

| Thành phần | Địa chỉ mặc định |
| --- | --- |
| Admin · tài khoản demo `admin` / `admin` | http://localhost:5000 |
| Kiosk | http://localhost:4000 |
| Swagger UI | http://localhost:8000/docs |
| MinIO Console · API lưu ảnh | http://localhost:9001 · http://localhost:9005 |
| Prometheus · Grafana | http://localhost:9090 · http://localhost:3000 |

RabbitMQ chỉ chạy trong mạng Compose. Để xem số liệu trong Grafana, thêm nguồn Prometheus với URL nội bộ `http://prometheus:9090`. Dừng dịch vụ bằng `docker compose down`.

### Khi nâng cấp từ cấu trúc cũ

- Giữ nguyên `.env` đang dùng. Đối chiếu với [.env.example](.env.example), đồng bộ `DB_USER`, `DB_PASSWORD`, `DB_NAME` với `DATABASE_URL`. Compose dùng `MINIO_ACCESS_KEY` và `MINIO_SECRET_KEY` cho cả MinIO và API. Kiểm tra giá trị cũ của `MINIO_USER` và `MINIO_PASSWORD` trước khi chuyển.
- Sao lưu cơ sở dữ liệu trước khi nâng cấp. Các thư mục `pg_data/`, `qdrant_data/`, `minio_data/` và `prometheus_data/` vẫn ở gốc. Đợi worker xử lý hết hàng đợi cũ trước khi chuyển từ `backend/temp_images/` sang `temp_images/`.
- Các cổng web giữ nguyên. Nếu chạy trên máy khác, cấu hình `MINIO_PUBLIC_URL` theo địa chỉ trình duyệt truy cập được. Camera cần localhost hoặc HTTPS.

## Bản đồ mã nguồn

| Thư mục | Trách nhiệm |
| --- | --- |
| [services/api](services/api) | FastAPI, router Admin và Kiosk, cấu hình, ORM, dịch vụ nghiệp vụ, Alembic và pytest |
| [services/worker](services/worker) | Nhận tác vụ đăng ký từ RabbitMQ, ghi vector vào Qdrant và chạy tiến trình dọn ảnh tạm |
| [web/admin](web/admin) | Đăng ký, tìm khách, theo dõi check-in và xem nhật ký |
| [web/kiosk](web/kiosk) | Webcam, phát hiện khuôn mặt, kiểm tra chớp mắt và WebSocket |
| [infra](infra) | Định tuyến Nginx và cấu hình thu thập chỉ số Prometheus |
| [scripts/db](scripts/db) | Sao lưu và khôi phục PostgreSQL |
| [scripts/dev](scripts/dev) | Kiểm tra webcam và thử gửi lặp ảnh đăng ký |
| [docs](docs) | Kiến trúc, API và kết quả rà soát |
| [.github/workflows](.github/workflows) | Kiểm thử, build và xuất image lên GHCR khi push vào main |

## Kịch bản demo

1. Trong Admin, mở **Đăng ký khách**. Thử ảnh không có mặt hoặc có hai mặt, sau đó đăng ký một chân dung hợp lệ với mã vé mới.
2. Kiểm tra tên và mã vé trong **Quản lý khách**. Chờ log worker xác nhận đã lưu vector. Đăng ký lại cùng mã phải bị từ chối.
3. Mở Kiosk, cấp quyền camera, nhìn thẳng và chớp mắt. Kiểm tra tên khách khi thành công. Quét lại để xác nhận vé đã dùng bị từ chối.
4. Kiểm tra nhật ký và tổng quan. Nhật ký tải lại sau mỗi 3 giây, danh sách khách và tổng quan sau mỗi 10 giây.

Nếu gặp lỗi 502, kiểm tra `docker compose logs backend_api nginx`. Nếu Kiosk chưa sẵn sàng, kiểm tra quyền camera, kết nối CDN, WebSocket và log tải trọng số. Nếu đăng ký thành công nhưng chưa quét được, xem `docker compose logs ai_worker`.

## Kiểm thử khi phát triển

Python 3.12 trong container và Node.js 22 cho hai giao diện. Chạy từ gốc repo.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r services/api/requirements-test.txt
(cd services/api && python -m pytest -q)
for app in web/admin web/kiosk; do
  (cd "$app" && npm ci && npm test && npm run build) || break
done
```

Các test API dùng SQLite tạm và mô phỏng dịch vụ ngoài. Test nhiều cổng cần `TEST_POSTGRES_URL` trỏ đến PostgreSQL thử nghiệm đã chạy migration. CI chuẩn bị riêng cơ sở dữ liệu này. Để chạy giao diện phát triển, dùng `npm run dev` ở từng thư mục web. Admin dùng cổng 5173, Kiosk dùng 5174. Vite chuyển tiếp `/api` đến API cổng 8000.

## Sao lưu

Chạy `bash scripts/db/backup_db.sh` khi PostgreSQL đang hoạt động. Chỉ khôi phục vào database trống bằng `bash scripts/db/restore_db.sh backups/ten_file.sql` với đúng tên file đã tạo. Bản SQL chỉ chứa PostgreSQL. Cần sao lưu riêng ảnh MinIO và vector Qdrant để khôi phục đầy đủ.

Dự án phục vụ đánh giá học phần. Vui lòng liên hệ tác giả trước khi sử dụng cho mục đích thương mại.
