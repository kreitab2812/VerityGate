# Kết quả rà soát

[Trang chính](../README.md) · [Luồng xử lý](architecture.md)

## Các thay đổi chính

| Khu vực | Phát hiện và cách xử lý |
| --- | --- |
| Cấu trúc | Đưa backend và worker vào `services/`, hai ứng dụng React vào `web/`. Tách cấu hình hạ tầng, script cơ sở dữ liệu và công cụ thử nghiệm. Đồng bộ đường dẫn Docker, CI và Vite. |
| Admin | Trang quản lý khách từng trùng hoàn toàn với mã camera Kiosk. Khôi phục trang từ commit `ca6b7b2`, kiểm tra tìm kiếm và lỗi xóa. Thống kê cảnh báo lấy từ log thay cho số cố định. Bỏ trạng thái máy chủ giả lập. |
| Kiosk | Client từng chờ `idle` khi API trả `failed`, khiến vòng quét không tiếp tục. Đã xử lý lại trạng thái và bỏ mã VIP cố định. |
| PostgreSQL | Migration ban đầu rỗng, mã ứng dụng từng tự sửa bảng khi import. Thêm revision mới để tạo bảng còn thiếu và cho phép nhật ký ẩn danh. Đặt khóa hàng khi check-in, commit trước khi trả kết quả. |
| AI và lưu trữ | Tách truy vấn nhận diện, nghiệp vụ vé và truy cập MinIO. Dùng cấu hình Qdrant chung, ký URL ảnh khi đọc. Worker giữ lại ảnh khi yêu cầu RabbitMQ đưa tác vụ trở lại hàng đợi. |
| Kiểm thử | Dùng API giả lập ở ranh giới dịch vụ ngoài, kiểm tra migration và cạnh tranh trên PostgreSQL riêng. CI build cả worker, chỉ xuất image khi push vào main. |

## Việc cần ưu tiên trước khi dùng dữ liệu thật

1. **Quyền truy cập.** Tài khoản Admin được kiểm tra trong mã React. API quản trị, URL ảnh và các cổng dịch vụ cần được giới hạn truy cập. Chỉ chạy demo trong môi trường cô lập.
2. **Xóa và tái sử dụng vé.** Xóa hồ sơ chỉ tác động PostgreSQL. Vector cũ vẫn có thể trỏ đến mã vé tái sử dụng. Tránh cấp lại mã đã xóa. Cần định danh bất biến và quy trình xóa đồng bộ cả ảnh, vector và tác vụ chờ.
3. **Đánh giá AI.** Chưa có số đo tỷ lệ nhận nhầm, từ chối nhầm hoặc độ trễ. Cần tập đánh giá tách biệt, thử nhiều điều kiện ánh sáng, ảnh in, video phát lại và hiệu chỉnh hai ngưỡng. Kiểm tra chớp mắt phía trình duyệt chưa đủ để kết luận chống giả mạo.
4. **Nhất quán khi lỗi.** PostgreSQL, RabbitMQ, MinIO và Qdrant chưa có cơ chế khôi phục thống nhất. Cần theo dõi trạng thái lập chỉ mục, giới hạn số lần thử lại và xử lý tác vụ trùng. API chấp nhận log an ninh nhưng giao diện Kiosk hiện chỉ cảnh báo che camera tại chỗ.
5. **Tái lập môi trường.** Một số image dùng tag `latest`, mô hình web tải từ CDN. Nên chốt phiên bản sau khi chạy thử toàn bộ stack. Script `bulk_mock_data.py` gửi lặp một ảnh nên phù hợp thử phát hiện trùng, không tạo được tập khách độc lập.

## Phạm vi xác minh

- Python 3.11, SQLite tạm và PostgreSQL 16.2 tạm. Bảy test API và nghiệp vụ đã qua. Alembic khớp ORM trên database mới và trường hợp mô phỏng bảng cũ có ràng buộc bắt buộc mã khách. Bốn yêu cầu đồng thời cho một vé cho kết quả một lần chấp nhận, ba lần từ chối.
- Node.js 24. Cả hai ứng dụng cài được từ lockfile, mỗi ứng dụng qua một test Vitest và build production. Vite cảnh báo bundle lớn hơn 500 kB.
- Chưa chạy Docker Compose, GitHub Actions, webcam thật hay toàn bộ chuỗi AI, RabbitMQ, MinIO và Qdrant. Các phiên bản mục tiêu trong Compose và CI gồm PostgreSQL 15, Python 3.12 và Node.js 22.
