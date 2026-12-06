# Bảng kiểm thử FITORA
Môi trường: Linux, Python/Tk, Xvfb. Dữ liệu tạm riêng. Các kết quả dưới đây dựa trên các khẳng định đã chạy trong test_fitora.py và gui_smoke.py, không phải nghiệm thu Windows.

| Mã | Loại | Đầu vào / thao tác | Mong đợi | Thực tế | Trạng thái |
|---|---|---|---|---|---|
| TC01 | Hợp lệ | admin và student / Password1 (fixture) | Vai trò admin/user | admin/user | PASS |
| TC02 | Không hợp lệ | student / wrong | Từ chối | ValueError | PASS |
| TC03 | Không hợp lệ | Email wrong | Từ chối | ValueError | PASS |
| TC04 | Hợp lệ | Gym 30 phút, cường độ 5 | Lưu 1 bản ghi | 1 bản ghi | PASS |
| TC05 | Hợp lệ | Cập nhật 30 → 45 phút | Tổng 45 phút | 45 | PASS |
| TC06 | Hợp lệ | Xóa bản ghi đã tạo | Danh sách rỗng | 0 bản ghi | PASS |
| TC07 | Hợp lệ | Lọc Gym, 2026-12-01; Yoga | 1; 0 bản ghi | 1; 0 | PASS |
| TC08 | Biên | 1 phút, cường độ 10 | Chấp nhận | Tổng 1 phút | PASS |
| TC09 | Biên không hợp lệ | 0 phút | Từ chối | ValueError | PASS |
| TC10 | Hợp lệ | Gym 30 phút, cường độ 5 | Điểm 165 | 165 | PASS |
| TC11 | Hợp lệ | 30 phút, mục tiêu 60 | 50% | 50% | PASS |
| TC12 | Không hợp lệ | JSON chứa bad, ghi [] | Giữ file gốc | bad | PASS |
| TC13 | Phân quyền | Admin thêm Gym cho student | owner=student | student | PASS |
| TC14 | Phân quyền | Admin tạo cho admin hoặc chủ sở hữu không tồn tại | Từ chối | ValueError | PASS |
| TC15 | Phân quyền | User tạo cho Admin | Từ chối | ValueError | PASS |
| TC16 | Phân quyền | User khác sửa bản ghi student | Từ chối | ValueError | PASS |
| TC17 | Phân quyền | Khóa student, đăng nhập, mở khóa, đăng nhập | Từ chối rồi thành công | ValueError rồi user | PASS |
| TC18 | Dữ liệu mẫu | seed() | 5 User, 90/15/15/15 bản ghi, không Admin | Đúng số lượng và chủ sở hữu | PASS |
| TC19 | API | Phản hồi mô phỏng hợp lệ | Lưu Squat JSON | Squat | PASS |
| TC20 | API | URLError mô phỏng | Giữ cache cũ | Squat | PASS |

Danh sách toàn bộ 43 ca nghiệp vụ: test_results.txt. 11 lượt GUI: gui_results.txt. Cần tự chạy lại trên Windows và ghi minh chứng. Các tài khoản student trong bảng là tài khoản tạm của bộ kiểm thử, không phải tài khoản dữ liệu mặc định.
