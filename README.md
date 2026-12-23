<p align="center">
  <img src="docs/assets/ticket-face-3d.png" width="180" alt="Logo TicketFaceRecognition" />
</p>

<h1 align="center">TicketFaceRecognition</h1>

<p align="center">
  <img alt="Course • AI system development practice" src="https://img.shields.io/badge/Course-AI%20system%20development%20practice-3730A3?style=for-the-badge&amp;labelColor=102536" />
</p>

<p align="center">
  <strong>Check-in sự kiện bằng nhận diện khuôn mặt</strong><br />
  Gắn chân dung với mã vé khi đăng ký, nhận diện khách tại cổng và từ chối vé đã sử dụng.
</p>

<p align="center">
  <a href="#hướng-dẫn-sử-dụng-admin-và-kiosk"><img alt="Web • Admin + Kiosk" src="https://img.shields.io/badge/Web-Admin%20%2B%20Kiosk-4338CA?style=flat-square&amp;labelColor=102536" /></a>
  <a href="#luồng-xử-lý"><img alt="API • FastAPI + WebSocket" src="https://img.shields.io/badge/API-FastAPI%20%2B%20WebSocket-0E7490?style=flat-square&amp;labelColor=102536" /></a>
  <a href="#chạy-thử"><img alt="Deploy • Docker Compose" src="https://img.shields.io/badge/Deploy-Docker%20Compose-1864AB?style=flat-square&amp;labelColor=102536" /></a>
  <br />
  <a href="#luồng-xử-lý"><img alt="Detection • RetinaFace" src="https://img.shields.io/badge/Detection-RetinaFace-0F766E?style=flat-square&amp;labelColor=102536" /></a>
  <a href="#luồng-xử-lý"><img alt="Embedding • ArcFace 512D" src="https://img.shields.io/badge/Embedding-ArcFace%20512D-6D4BCD?style=flat-square&amp;labelColor=102536" /></a>
  <a href="#luồng-xử-lý"><img alt="Search • Qdrant" src="https://img.shields.io/badge/Search-Qdrant-B45309?style=flat-square&amp;labelColor=102536" /></a>
  <a href="#kết-quả"><img alt="Tests • 7 Python + 2 Web" src="https://img.shields.io/badge/Tests-7%20Python%20%2B%202%20Web-047857?style=flat-square&amp;labelColor=102536" /></a>
</p>

[Mô tả đề tài](#mô-tả-đề-tài) · [Chạy thử](#chạy-thử) · [Admin và Kiosk](#hướng-dẫn-sử-dụng-admin-và-kiosk) · [Luồng xử lý](#luồng-xử-lý) · [Kết quả](#kết-quả) · [Cấu trúc](#cấu-trúc-dự-án) · [Tái lập](#tái-lập-thực-nghiệm) · [Kiểm thử](#kiểm-tra-trước-khi-commit) · [Giới hạn](#nguồn-dữ-liệu-và-giới-hạn)

## Mô tả đề tài

**Tên đề tài** — Xây dựng hệ thống check-in sự kiện bằng nhận diện khuôn mặt nhằm hạn chế chuyển nhượng và tái sử dụng vé.

*Face Recognition for Event Check-in and the Prevention of Ticket Transfer and Reuse.*

### Bài toán và động lực

Một khách đăng ký vé `EVT-001` và chuyển ảnh chụp mã vé cho người khác. Nếu cổng chỉ kiểm tra mã còn hiệu lực, người đến trước có thể dùng vé. Ngay cả khi xác định đúng khách, hai cổng cùng xử lý một vé cũng có thể cùng cho phép vào nếu mỗi cổng đọc trạng thái trước khi cổng kia kịp cập nhật.

Đề tài giải quyết hai câu hỏi riêng. **Khuôn mặt trước camera khớp với hồ sơ nào? Vé của hồ sơ đó còn quyền vào cổng không?** Phần nhận diện tìm một ứng viên trong kho khuôn mặt. Phần quản lý vé kiểm tra và ghi nhận lượt sử dụng trong cơ sở dữ liệu.

### Cách tiếp cận

- **Đăng ký khách.** Quản trị viên nhập tên, mã vé và ảnh chân dung. API kiểm tra trùng mã và khuôn mặt. Worker xử lý ảnh để lưu vector đặc trưng vào Qdrant.
- **Nhận diện tại cổng.** Trình duyệt kiểm tra số khuôn mặt và chuyển động chớp mắt. Kiosk gửi một ảnh qua WebSocket. API tìm khuôn mặt gần nhất trong các hồ sơ đã đăng ký.
- **Kiểm soát lượt vào.** PostgreSQL khóa bản ghi vé trong khi API kiểm tra trạng thái và ghi nhật ký. Kiosk nhận kết quả sau khi giao dịch hoàn tất.

### Đầu ra và cách diễn giải

Khách không cần nhập mã vé tại Kiosk. Hệ thống tìm kiếm một khuôn mặt trong nhiều hồ sơ đã đăng ký, thường gọi là nhận diện **1:N**. Với ví dụ `EVT-001`, cùng một khuôn mặt có thể nhận hai kết quả khác nhau ở hai lượt quét.

| Tình huống | Phản hồi API | Kiosk hiển thị |
| --- | --- | --- |
| Tìm thấy khách và vé chưa dùng | `success` · `granted` | Lời chào kèm tên khách |
| Tìm thấy khách nhưng vé đã dùng | `error` · `denied` | Cảnh báo vé đã sử dụng |
| Không tìm thấy ứng viên đạt ngưỡng | `failed` | Yêu cầu thử lại |
| Vector trỏ đến hồ sơ không còn trong PostgreSQL | `error` | Báo lỗi đồng bộ |

## Chạy thử

### Xem trực tiếp trên GitHub

- [Sơ đồ kiến trúc](docs/architecture.md) mô tả đường đi của ảnh khi đăng ký và khi quét tại cổng.
- [Hợp đồng API](docs/api_contract.md) liệt kê các endpoint, định dạng ảnh và phản hồi WebSocket.
- [Báo cáo rà soát](docs/review.md) ghi lại môi trường kiểm thử, những lỗi đã sửa và giới hạn còn lại.

### Chạy bằng Docker Compose

> **Phạm vi demo.** Chỉ chạy trên máy thử nghiệm trong mạng cô lập và dùng ảnh được phép sử dụng. Tài khoản Admin được kiểm tra ở giao diện React. API quản trị chưa có cơ chế xác thực riêng.

Chuẩn bị Docker Compose v2, webcam và kết nối Internet để tải image, trọng số DeepFace và mô hình dùng trong trình duyệt. Chạy các lệnh sau từ thư mục gốc.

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

## Hướng dẫn sử dụng Admin và Kiosk

### Đăng ký khách

Mở [Admin](http://localhost:5000), đăng nhập bằng tài khoản demo và chọn **Đăng ký khách**. Nhập tên, mã vé rồi chụp ảnh hoặc tải một chân dung rõ mặt. Có thể thử ảnh phong cảnh hoặc ảnh hai người để kiểm tra phản hồi của biểu mẫu.

Sau khi lưu, mở **Quản lý khách** và tìm theo tên hoặc mã vé. Nếu đã thấy hồ sơ nhưng Kiosk chưa nhận ra khách, kiểm tra tiến trình lập chỉ mục bằng `docker compose logs -f ai_worker`. API có thể trả kết quả đăng ký trước khi worker ghi xong vector.

### Quét tại cổng

Mở [Kiosk](http://localhost:4000), cấp quyền camera, đứng một mình trong khung hình và chớp mắt khi có yêu cầu. Sau lượt thành công, đợi giao diện trở về trạng thái sẵn sàng rồi quét lại cùng người để thử tình huống vé đã dùng.

Màn hình chuyển sang chế độ nghỉ sau 30 giây không thấy mặt. Bộ phát hiện vẫn hoạt động để đánh thức giao diện khi có người đến gần.

### Theo dõi sự kiện

| Màn hình Admin | Nội dung cần quan sát | Chu kỳ cập nhật |
| --- | --- | --- |
| Tổng quan | Tổng khách, số đã vào, số đang chờ, cảnh báo và tỷ lệ check-in | 10 giây |
| Quản lý khách | Tên, ảnh, mã vé, trạng thái và thời gian đăng ký | 10 giây |
| Nhật ký an ninh | Thời gian, kết quả từng lượt và ảnh nếu lưu thành công | 3 giây |

Tổng quan tính số cảnh báo bằng số bản ghi có trạng thái khác `Hợp lệ`. Một vé được quét lại nhiều lần có thể tạo nhiều cảnh báo. Vì vậy, số cảnh báo và số khách vi phạm là hai đại lượng khác nhau.

### Xử lý sự cố

| Dấu hiệu | Cách kiểm tra |
| --- | --- |
| Nginx trả 502 | Xem `docker compose logs backend_api nginx` và kiểm tra API đã khởi động xong chưa. |
| Kiosk dừng ở bước tải mô hình | Kiểm tra kết nối CDN và quyền camera của trình duyệt. |
| Đăng ký xong nhưng chưa quét được | Kiểm tra log `ai_worker`, kết nối RabbitMQ và collection `attendees` trong Qdrant. |
| Ảnh cũ không hiển thị | Tải lại danh sách để nhận URL mới. URL ký có hiệu lực 10 phút. Kiểm tra `MINIO_PUBLIC_URL` nếu vẫn lỗi. |

## Luồng xử lý

```mermaid
flowchart LR
    A[Admin] -->|Thông tin vé và ảnh| API[FastAPI]
    K[Kiosk] -->|Ảnh qua WebSocket| API
    API -->|Hồ sơ và lượt vào| DB[(PostgreSQL)]
    API -->|Chân dung và ảnh check-in| S[(MinIO)]
    API -->|Tác vụ đăng ký| MQ[RabbitMQ]
    MQ --> W[AI worker]
    W -->|Ghi vector 512 chiều| Q[(Qdrant)]
    API -->|Tra cứu khuôn mặt| Q
    API -->|Kết quả check-in| K
```

### Từ khung hình đến vector

| Bước | Thành phần | Vai trò |
| --- | --- | --- |
| Kiểm tra khung hình | TinyFaceDetector | Phát hiện số khuôn mặt trên trình duyệt |
| Theo dõi mắt | FaceLandmark68TinyNet | Ước lượng 68 điểm mốc và tính tỷ lệ mở mắt tại Kiosk |
| Định vị khuôn mặt | RetinaFace | Phát hiện khuôn mặt trong ảnh gửi đến máy chủ |
| Trích xuất đặc trưng | ArcFace qua DeepFace | Biểu diễn khuôn mặt bằng một vector 512 chiều |
| Tìm kiếm | Qdrant | Xếp hạng hồ sơ theo độ tương đồng cosine |

Kiosk ghi nhận mắt khép khi tỷ lệ mở mắt trung bình xuống dưới **0,25**, sau đó xác nhận chớp mắt khi tỷ lệ vượt **0,30**. Điều kiện này được kiểm tra trong trình duyệt.

### Hai lần tra cứu phục vụ hai mục đích

Khi [đăng ký](services/api/app/api/router_admin.py), API báo trùng nếu ứng viên gần nhất có điểm cosine **lớn hơn 0,85**. Khi [check-in](services/api/app/api/router_kiosk.py), API yêu cầu Qdrant trả tối đa một ứng viên với ngưỡng **0,1**. Điểm cosine không biểu thị xác suất nhận diện đúng. Hai ngưỡng hiện tại cần được đánh giá trên dữ liệu độc lập.

RabbitMQ chỉ tham gia luồng đăng ký. Khi quét tại cổng, API trực tiếp tìm vector, tra cứu vé và trả kết quả qua WebSocket.

## Kết quả

### Kiểm thử phần mềm

Kết quả dưới đây được ghi nhận trong [lần rà soát cục bộ](docs/review.md) với Python 3.11, PostgreSQL 16.2 và Node.js 24.

| Hạng mục | Kết quả | Phạm vi |
| --- | --- | --- |
| [API](services/api/tests/test_api.py) | 6/6 đạt | Trạng thái API, đăng ký, trùng vé, ảnh lỗi, nhật ký, quét lại và URL ảnh |
| [Nhiều cổng](services/api/tests/test_concurrency.py) | 1/1 đạt | Bốn yêu cầu cùng dùng một vé trên PostgreSQL |
| [Admin](web/admin/src/tests/App.test.jsx) | 1/1 đạt | Đăng nhập, lọc khách và kiểm tra số cảnh báo |
| [Kiosk](web/kiosk/src/tests/App.test.jsx) | 1/1 đạt | Xử lý lượt quét thất bại và phản hồi thành công tiếp theo |
| Hai giao diện | Build thành công | Cả hai có cảnh báo dung lượng gói sau build vượt 500 kB |

### Khi bốn cổng cùng xử lý một vé

Bài kiểm thử tạo một vé chưa sử dụng, mở bốn phiên cơ sở dữ liệu và gọi cùng [hàm check-in](services/api/app/services/ticket_service.py). Kết quả ghi nhận **một lần chấp nhận, ba lần từ chối và bốn bản ghi nhật ký**. Bài này kiểm tra tính nhất quán của giao dịch sau khi có mã vé.

### Phạm vi đánh giá AI

Các test API mô phỏng nhận diện và các dịch vụ ngoài. Chưa có phép đo tỷ lệ nhận nhầm, từ chối nhầm hay độ trễ từ camera đến phản hồi. Toàn bộ hệ thống Docker Compose với webcam, mô hình thật, RabbitMQ, MinIO và Qdrant cũng chưa được xác minh trong lần chạy trên.

## Cấu trúc dự án

```text
TicketFaceRecognition/
├── .github/workflows/      Kiểm thử và build image
├── services/
│   ├── api/                FastAPI, Alembic và pytest
│   └── worker/             Lập chỉ mục khuôn mặt và dọn ảnh tạm
├── web/
│   ├── admin/              Quản trị sự kiện
│   └── kiosk/              Camera và WebSocket
├── infra/
│   ├── nginx/              Định tuyến giao diện và API
│   └── prometheus/         Thu thập chỉ số
├── scripts/
│   ├── db/                 Sao lưu và khôi phục
│   └── dev/                Công cụ thử camera và đăng ký
├── docs/                   Kiến trúc, API, rà soát và logo
├── .env.example
└── docker-compose.yml
```

### Tệp cần tìm khi đối chiếu kết quả

| Nội dung | Mã nguồn |
| --- | --- |
| Kiểm tra chớp mắt và gửi ảnh | [Kiosk App](web/kiosk/src/App.jsx) |
| Kiểm tra ảnh đăng ký | [AddAttendee](web/admin/src/pages/AddAttendee.jsx) |
| Tra cứu vector và xử lý vé | [vision_service.py](services/api/app/services/vision_service.py) · [ticket_service.py](services/api/app/services/ticket_service.py) |
| Ghi vector và dọn ảnh | [task_embedding.py](services/worker/tasks/task_embedding.py) · [cleanup_task.py](services/worker/tasks/cleanup_task.py) |
| Lưu ảnh và tạo URL tạm thời | [storage_service.py](services/api/app/services/storage_service.py) |
| Cấu hình triển khai | [Compose](docker-compose.yml) · [Nginx](infra/nginx/nginx.conf) · [Prometheus](infra/prometheus/prometheus.yml) |

## Tái lập thực nghiệm

### 1. Kiểm tra luồng đăng ký và check-in

Dùng một mã vé mới và một chân dung được phép sử dụng. Ghi lại mã vé, thời gian và phản hồi của từng lượt. Đối chiếu với bảng sau trong Admin.

| Thao tác | Kết quả mong đợi |
| --- | --- |
| Đăng ký lần đầu | Khách xuất hiện ở trạng thái chờ check-in |
| Đăng ký lại cùng mã | API từ chối mã trùng |
| Quét sau khi worker đã lưu vector | Nếu khớp đúng hồ sơ, vé chuyển sang trạng thái đã dùng |
| Quét lại cùng khách | Kiosk từ chối và nhật ký ghi thêm một cảnh báo |

### 2. Chuẩn bị môi trường kiểm thử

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

### 3. Tái lập kiểm thử nhiều cổng

Dùng PostgreSQL thử nghiệm riêng, trống và có thể xóa sau khi chạy. Các lệnh dưới đây giả định môi trường Python ở bước 2 đã được kích hoạt. Thay thông tin kết nối mẫu bằng địa chỉ database thử nghiệm của bạn.

```bash
(
  cd services/api
  export DATABASE_URL='postgresql://user:password@localhost:5432/ticket_test'
  export TEST_POSTGRES_URL="$DATABASE_URL"
  export MINIO_URL=localhost:9000 MINIO_ACCESS_KEY=test MINIO_SECRET_KEY=test-secret
  export MQ_USER=test MQ_PASSWORD=test
  alembic upgrade head && alembic check && python -m pytest -q
)
```

## Kiểm tra trước khi commit

Chạy các test Python và hai lệnh build ở [bước 2](#2-chuẩn-bị-môi-trường-kiểm-thử). Nếu thay đổi logic vé hoặc migration, chạy thêm bài kiểm thử PostgreSQL ở bước 3. Kiểm tra cấu hình và các tệp sắp đưa vào Git.

```bash
docker compose config --quiet
git diff --check
git status --short
```

[GitHub Actions](.github/workflows/ci.yml) cấu hình PostgreSQL 15, Python 3.12 và Node.js 22. Khi kiểm thử thành công, workflow build image cho API, worker, Admin và Kiosk. Bước đẩy image lên GHCR chỉ chạy khi push vào `main`.

## Nguồn dữ liệu và giới hạn

### Dữ liệu sinh trắc học

Ảnh chân dung do quản trị viên cung cấp, ảnh check-in đến từ webcam. PostgreSQL lưu hồ sơ và nhật ký, MinIO lưu ảnh, Qdrant lưu vector. Xóa hồ sơ trong Admin hiện chỉ xóa bản ghi PostgreSQL và nhật ký liên quan. Tránh cấp lại mã vé đã xóa khi vector cũ còn tồn tại.

### Sao lưu và khôi phục

Chạy `bash scripts/db/backup_db.sh` khi PostgreSQL đang hoạt động. Chỉ khôi phục vào database trống bằng `bash scripts/db/restore_db.sh backups/ten_file.sql` với đúng tên file đã tạo. Bản SQL chỉ chứa PostgreSQL. Cần sao lưu riêng ảnh MinIO và vector Qdrant để khôi phục đầy đủ.

### Hướng đánh giá tiếp theo

Tách ảnh đăng ký khỏi ảnh kiểm thử, bổ sung người chưa đăng ký và thử nhiều điều kiện ánh sáng. Ghi riêng trường hợp nhận sai người, từ chối khách hợp lệ và chấp nhận người chưa đăng ký. Thử thêm ảnh in và video phát lại để đánh giá giới hạn của bước chớp mắt. Đo thời gian phản hồi từ lúc Kiosk gửi ảnh đến khi nhận kết quả ở các mức tải khác nhau.

---

**Bài tập lớn môn Thực hành phát triển hệ thống trí tuệ nhân tạo** · AIT3004_4 · Học kỳ 2, 2025–2026 · Trường Đại học Công nghệ, ĐHQG Hà Nội (UET–VNU)

- **Sinh viên** Đinh Mạnh Cường · 24022274 · Phát triển giao diện, API, luồng AI và hạ tầng
- **Giảng viên hướng dẫn** ThS. Nguyễn Hải Toàn, CN. Hoàng Phi Hùng, CN. Long Trí Thái Sơn

*AI system development practice*

Dự án phục vụ đánh giá học phần. Vui lòng liên hệ tác giả trước khi sử dụng cho mục đích thương mại.
