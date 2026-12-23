# Giao tiếp giữa web và FastAPI

Các đường dẫn dưới đây dùng trực tiếp tại `http://localhost:8000`. Qua Nginx hoặc Vite, thêm tiền tố `/api`. Ví dụ, Admin gọi `/api/admin/attendees`. Xem thêm [Swagger UI](http://localhost:8000/docs).

| Phương thức | Đường dẫn | Dữ liệu và kết quả |
| --- | --- | --- |
| GET | `/` | Trả về `status` và `message` của API. Không kiểm tra các dịch vụ phụ thuộc. |
| POST | `/admin/add_attendee` | Multipart gồm `name`, `ticket_code`, `file`. Thành công trả thêm `id`. |
| GET | `/admin/attendees` | Danh sách khách theo thời gian tạo giảm dần, gồm mã vé, ảnh và `is_checked_in`. |
| GET | `/admin/logs` | Nhật ký mới nhất trước. `attendee_id` và `image_url` có thể là `null`. |
| DELETE | `/admin/attendee/{id}` | Xóa khách và log liên quan trong PostgreSQL. Ảnh MinIO và vector Qdrant vẫn còn. |
| POST | `/log_security` | JSON gồm `image_data` dạng Base64 và `status`. Tạo log không gắn khách. |
| GET | `/metrics` | Chỉ số cho Prometheus. |

Các thao tác ghi có thể trả HTTP 200 kèm `status: "error"`. Kiểm tra trường `status` trước khi cập nhật giao diện. URL ảnh do API ký có hiệu lực 10 phút. Tải lại danh sách để lấy URL mới.

## WebSocket

Kiosk kết nối `ws://localhost:4000/api/ws/scan` hoặc trực tiếp `ws://localhost:8000/ws/scan`. Mỗi tin nhắn gửi là một chuỗi bắt đầu bằng `data:image/jpeg;base64,` rồi đến dữ liệu ảnh. API trả JSON.

```json
{"status":"success","access":"granted","name":"An","message":"Hợp lệ: Xin chào An"}
```

| status | access | Cách xử lý |
| --- | --- | --- |
| success | granted | Hiển thị tên khách và kết quả thành công |
| error | denied | Cảnh báo vé đã dùng |
| failed | Vắng mặt | Chưa nhận diện được, cho phép thử lại |
| error | Vắng mặt | Lỗi dịch vụ hoặc đồng bộ, giữ cổng đóng |
