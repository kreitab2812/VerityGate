# Kiến trúc hệ thống

[Trang chính](../README.md) · [Hợp đồng API](api_contract.md)

```mermaid
flowchart LR
    Browser[Trình duyệt] --> Gateway[Nginx]
    Gateway -->|5000| Admin[React Admin]
    Gateway -->|4000| Kiosk[React Kiosk]
    Gateway -->|REST và WebSocket qua /api| API[FastAPI]
    API --> PG[(PostgreSQL)]
    API --> Images[(MinIO)]
    API -->|Tra cứu| QD[(Qdrant)]
    API -->|ticket_processing| MQ[RabbitMQ]
    MQ --> Worker[AI worker]
    Worker -->|Ghi vector| QD
    API --> Temp[(Ảnh tạm)]
    Worker --> Temp
    Cleanup[Cleanup worker] --> Temp
    Prometheus --> API
    Prometheus --> MQ
    Grafana -.-> Prometheus
```

## Đăng ký khách

Admin dùng TinyFaceDetector để kiểm tra số khuôn mặt. API kiểm tra mã vé, ghi ảnh tạm rồi dùng RetinaFace và ArcFace để đối chiếu với collection `attendees`. Nếu điểm cosine cao nhất lớn hơn 0,85, API báo trùng khuôn mặt.

API tải ảnh lên MinIO, tạo bản ghi PostgreSQL, gửi tên, mã vé và đường dẫn ảnh qua RabbitMQ rồi commit. Worker đọc ảnh từ thư mục dùng chung `/code/temp_images`, trích xuất lại vector 512 chiều và ghi vào Qdrant. Vì vậy, phản hồi đăng ký thành công có thể đến trước khi Kiosk tra được khách. Tiến trình dọn dẹp kiểm tra mỗi giờ và xóa file cũ hơn một giờ.

## Check-in

```mermaid
sequenceDiagram
    participant K as Kiosk
    participant A as FastAPI
    participant Q as Qdrant
    participant M as MinIO
    participant P as PostgreSQL
    K->>K: Kiểm tra một mặt và chớp mắt
    K->>A: Gửi ảnh qua WebSocket
    A->>A: RetinaFace và ArcFace
    A->>Q: Tìm vector gần nhất
    Q-->>A: Kết quả tìm kiếm
    alt Không có kết quả phù hợp
        A-->>K: failed
    else Có mã vé
        A->>M: Lưu ảnh check-in
        A->>P: Khóa hàng theo mã vé
        alt Có hồ sơ
            A->>P: Ghi trạng thái và nhật ký, commit
            A-->>K: granted hoặc denied
        else Thiếu hồ sơ
            A-->>K: Lỗi đồng bộ
        end
    end
```

Kiosk dùng TinyFaceDetector và FaceLandmark68TinyNet để tính tỷ lệ mở mắt. Vòng quét theo dõi mắt khép dưới 0,25 rồi mở trên 0,30. Màn hình nghỉ sau 30 giây không thấy mặt nhưng vẫn chạy bộ phát hiện để đánh thức giao diện. Kiểm tra này diễn ra trong trình duyệt.

API tìm một ứng viên với ngưỡng cosine 0,1. Đây là tham số trong mã nguồn, chưa có kết quả hiệu chỉnh trên tập kiểm thử. Cả hai luồng đều dùng [dịch vụ nhận diện](../services/api/app/services/vision_service.py). Chỉ luồng đăng ký gửi tác vụ đến worker.
