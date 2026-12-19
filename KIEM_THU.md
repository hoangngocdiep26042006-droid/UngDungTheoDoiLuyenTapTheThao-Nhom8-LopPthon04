# Kiểm thử FITORA cá nhân
Phiên bản loại bỏ quản trị. Chạy `python -m unittest discover -v` trong thư mục mã nguồn. Các bài GUI chạy riêng `python gui_smoke.py`, `python gui_upgrade.py`, `python gui_personalization.py`, `python gui_account_id.py`, `python gui_planner.py`. Các bài test dùng thư mục tạm; API mô phỏng.

| ID | Kiểm thử | Kết quả mong đợi | Kết quả thực tế Linux | Trạng thái |
|---|---|---|---|---|
| 01 | Đăng nhập đúng/sai | Đúng vào ứng dụng, sai báo lỗi | Đúng mong đợi | Đạt |
| 02 | Đăng ký, regex và mật khẩu | Từ chối dữ liệu sai/trùng, mật khẩu ngắn | Đúng mong đợi | Đạt |
| 03 | Đổi mật khẩu | Mật khẩu mới hoạt động, không có mã tài khoản | Đúng mong đợi | Đạt |
| 04 | Thêm/sửa/xóa nhật ký | JSON và tổng phút cập nhật | Đúng mong đợi | Đạt |
| 05 | Lọc và tìm Unicode | Trả đúng bản ghi | Đúng mong đợi | Đạt |
| 06 | Cô lập dữ liệu | Tài khoản khác không đọc/sửa/xóa được bản ghi qua manager | Đúng mong đợi | Đạt |
| 07 | Kế hoạch trùng | Từ chối trùng, lưu nhiều bài hợp lệ | Đúng mong đợi | Đạt |
| 08 | Mục tiêu và kế hoạch | Tiến độ tính từ nhật ký phù hợp | Đúng mong đợi | Đạt |
| 09 | BMI và mục tiêu cân nặng | Tính đúng, từ chối mục tiêu không phù hợp | Đúng mong đợi | Đạt |
| 10 | Xuất CSV | Đúng dữ liệu và Unicode | Đúng mong đợi | Đạt |
| 11 | JSON hỏng | Không ghi đè file lỗi | Đúng mong đợi | Đạt |
| 12 | API mô phỏng | Chuẩn hóa, phân trang, giữ cache nếu lỗi | Đúng mong đợi | Đạt |
| 13 | Giao diện | 6 tab, không có trang quản trị; đổi tài khoản không thấy dữ liệu cũ | Đúng mong đợi | Đạt |
| 14 | Thư viện | Người dùng có nút cập nhật thư viện | Đúng mong đợi | Đạt |
| 15 | Biểu đồ và điều hướng | Chạy ở hai kích thước cửa sổ, không lỗi callback | Đúng mong đợi | Đạt |

Log chi tiết: test_results.txt (62 ca), gui_smoke_results.txt, gui_upgrade_results.txt, gui_personalization_results.txt, gui_account_id_results.txt. Chưa kiểm thử Windows thực tế, file EXE, đồng bộ Internet thật; cần nghiệm thu trên máy nhóm trước khi nộp. Nếu dùng bộ chọn ngày dự phòng trong Linux, vẫn cần kiểm tra tkcalendar thật trên Windows.

| 16 | Tạo lịch 7 ngày | Xem trước, lưu 3 buổi, giữ ngày nghỉ | Đúng mong đợi | Đạt |
| 17 | Chống ghi đè lịch | Từ chối lưu lại đề xuất trùng | Đúng mong đợi | Đạt |
| 18 | BMI thấp | Yêu cầu xác nhận phù hợp vận động nhẹ | Đúng mong đợi | Đạt |

GUI bổ sung: gui_planner_results.txt.

## Kiểm thử bổ sung phiên bản tự động hóa
Chạy `python -m unittest discover -v` (70 ca) và `python gui_automation.py` (3 nhóm kiểm thử giao diện). Các test dùng thư mục tạm, không sửa dữ liệu demo. Xem test_results.txt và gui_automation_results.txt. Bao gồm đồng hồ tạm dừng/tiếp tục, không ghi buổi quá ngắn, thống kê theo kỳ và tách biệt tài khoản, chuyển lịch có xác nhận và kiểm tra đề xuất cũ, chuỗi ngày/huy hiệu, năm loại CSV và khoảng ngày, chống công thức CSV, sao lưu ZIP, chặn bắt đầu khi mệt, lưu nhật ký qua đồng hồ mô phỏng. Chưa kiểm thử Windows/EXE/API thật.

## Sửa nhắc lịch
Nhắc lịch, thẻ Tổng quan và danh sách bắt đầu tập dùng chung FitnessManager.pending_today(). Chỉ nhắc kế hoạch hôm nay còn thiếu thời lượng; danh sách tập hiển thị phút còn lại. Kiểm thử thêm: test_reminder.py và gui_reminder.py (Linux/Xvfb), xem gui_reminder_results.txt.

Bổ sung test_timer_limit.py: kiểm tra giới hạn đồng hồ, tạm dừng/tiếp tục, phần phút lẻ và giới hạn tiến độ 100% không sửa dữ liệu lịch sử. Kết quả mới: 73/73 unittest đạt, gui_automation.py đạt trên Linux/Xvfb với đồng hồ mô phỏng. Chưa nghiệm thu Windows.

Kiểm thử bổ sung: `python gui_progress.py` (xem gui_progress_results.txt).

Bản nâng cấp thuật toán: 76 ca unittest đạt; gui_planner.py đạt trên Linux/Xvfb (xem log). Kiểm tra ngày rảnh, giới hạn phút, phân bổ khởi động/thả lỏng, tránh ngày có lịch, dụng cụ và trường hợp BMI thấp. Chưa nghiệm thu Windows/EXE/API trực tiếp.

## Giao diện bo góc
Thanh tiêu đề, điều hướng, thẻ tổng quan và biểu đồ đã được chỉnh theo mẫu. Kiểm thử Linux/Xvfb: 76 ca nghiệp vụ, GUI smoke, progress, planner và scroll đạt. Chưa nghiệm thu Windows.
