# FITORA – Ứng dụng theo dõi luyện tập cá nhân

Đề tài 16 – học phần Lập trình Python. Đây là **phiên bản cá nhân hóa** của FITORA: giao diện tập trung cho **từng người dùng**, không có khu vực quản trị, không có chức năng theo dõi người dùng khác và mọi dữ liệu được lưu cục bộ trên máy.

## Tài khoản minh họa
| Tên đăng nhập | Email | Mật khẩu demo |
|---|---|---|
| ngocdiep | diep0062@gmail.com | diep12345 |
| thuydung | dung0070@gmail.com | dung12345 |
| huyenny | ny0254@gmail.com | huyenny12345 |
| kimphung | phung0270@gmail.com | phung12345 |

> Dữ liệu trong gói là dữ liệu minh họa để chạy thử. Khi sử dụng thực tế, người dùng có thể tạo tài khoản mới và nhập dữ liệu riêng.

## Điểm nổi bật của phiên bản cá nhân
- Giao diện đăng nhập và bảng điều khiển được thiết kế lại theo hướng trực quan, gọn gàng và dễ quan sát hơn.
- Không còn mô hình quản trị viên; mỗi tài khoản là một hồ sơ luyện tập cá nhân độc lập.
- Thanh tiêu đề hiển thị họ tên; nhấp vào họ tên để xem hồ sơ cá nhân (họ tên, tên đăng nhập và email). Menu gồm Xuất CSV, Sao lưu dữ liệu và Thoát. Đổi mật khẩu và Đăng xuất nằm trong hồ sơ cá nhân. Báo cáo tuần và Thành tích chỉ nằm ở Tổng quan.
- Bộ dữ liệu mẫu có bốn tài khoản độc lập. Mỗi người chỉ thấy dữ liệu của chính mình.
- Không có mã tài khoản; username dùng để tách dữ liệu. Giao diện không có khung giới thiệu hay thông tin nguồn dài.

## Chức năng chính
### 1. Tổng quan
- Hiển thị tổng thời lượng, số buổi, tiến độ mục tiêu, lịch hôm nay và biểu đồ.
- Phân tích nhanh tiến độ thực hiện trong 7 ngày gần nhất.
- Hiển thị biểu đồ mục tiêu và biểu đồ hoạt động theo môn hoặc theo ngày.

### 2. Kế hoạch
- Tạo kế hoạch tự động: chọn ngày bắt đầu, xem 7 ngày (3 buổi xen ngày nghỉ), bỏ qua ngày đã có lịch, giảm thời lượng nếu cần rồi lưu. Không tự ghi nhật ký. Với BMI thấp, cần xác nhận đã được chuyên gia cho phép vận động nhẹ trước khi tạo lịch.
- Lên lịch tập theo ngày, môn, bài tập và thời lượng.
- Chọn bài từ thư viện có sẵn.
- Cho phép thêm, cập nhật, xóa và lọc kế hoạch.
- Có chức năng chuyển nhanh từ kế hoạch sang nhật ký thực tế.

### 3. Nhật ký
- Ghi nhận các buổi tập thực tế.
- Lưu thời lượng, cường độ và tên bài tập.
- Hỗ trợ tìm kiếm, lọc dữ liệu và xuất CSV.

### 4. Mục tiêu
- Tạo mục tiêu luyện tập theo khoảng ngày.
- Theo dõi phần trăm hoàn thành dựa trên tổng phút luyện tập thực tế.
- Hiển thị vòng tiến độ trực quan.

### 5. Chỉ số cơ thể
- Nhập cân nặng và chiều cao.
- Tự động tính BMI.
- Theo dõi lịch sử chỉ số theo thời gian.
- Liên kết với mục tiêu cân nặng cá nhân.

### 6. Mục tiêu cân nặng & gợi ý
- Đặt mục tiêu cân nặng mong muốn.
- Theo dõi tiến độ đạt mục tiêu.
- Đưa ra gợi ý bài tập tham khảo theo mục tiêu và sở thích vận động.

### 7. Thư viện bài tập
- Tìm kiếm bài tập theo tên, môn, nhóm cơ và dụng cụ.
- Cập nhật danh mục từ các nguồn công khai.
- Đưa bài tập trực tiếp vào kế hoạch hoặc nhật ký.

## Hướng dẫn chạy chương trình
1. Giải nén dự án vào một thư mục có quyền ghi.
2. Mở CMD hoặc Terminal trong thư mục chứa mã nguồn.
3. Cài thư viện:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Chạy chương trình:
   ```bash
   python main.py
   ```
5. Đăng nhập bằng tài khoản minh họa ở trên hoặc nhấn **Tạo tài khoản mới** để tạo tài khoản cá nhân.

## Dữ liệu đi kèm
- `data/`: dữ liệu mặc định để chạy trực tiếp.
- `sample_data/`: dữ liệu mẫu dùng khi chạy `python main.py --sample`.
- `sample.csv`: tệp CSV minh họa cho chức năng xuất dữ liệu.

Tạo lại dữ liệu mẫu: `python seed.py --reset` (chỉ đặt lại sample_data). Không ghi đè thư mục data đang sử dụng. JSON không mã hóa; người có quyền truy cập file trực tiếp vẫn có thể đọc dữ liệu.

## Cấu trúc mã nguồn
- `main.py`: khởi chạy chương trình.
- `config.py`: cấu hình chung.
- `auth.py`: đăng ký, đăng nhập, đổi mật khẩu.
- `models.py`: các lớp dữ liệu và kiểm tra hợp lệ.
- `manager.py`: nghiệp vụ CRUD và thống kê.
- `storage.py`: đọc/ghi dữ liệu JSON.
- `ui.py`: giao diện Tkinter.
- `api.py`: thư viện bài tập công khai.
- `weight_goal.py`: xử lý mục tiêu cân nặng.
- `widgets.py`: widget vòng tiến độ.
- `date_widget.py`: chọn ngày.
- `navigation.py`: điều hướng tab.
- `ime.py`: hỗ trợ bộ gõ tiếng Việt trên Windows.

## Đóng gói và kiểm thử
- Có thể chạy `BUILD.bat` để đóng gói EXE bằng PyInstaller.
- Sau khi đóng gói, cần kiểm tra đăng nhập, thêm/sửa/xóa dữ liệu, xuất CSV và lưu dữ liệu sau khi mở lại ứng dụng.
- Các tệp `test_*.py`, `gui_*.py` và `KIEM_THU.md` dùng cho mục đích kiểm thử trong quá trình phát triển.

## Nguồn tham khảo dữ liệu bài tập
- wger: https://wger.de/api/v2/exerciseinfo/?language=2&limit=50
- Free Exercise DB: https://github.com/yuhonas/free-exercise-db

Các nguồn trên chỉ được dùng để lấy **danh mục bài tập công khai**; ứng dụng không gửi dữ liệu cá nhân của người dùng lên mạng.

## Dữ liệu demo đã chốt
| Tài khoản | kg hiện tại | cm | kg mục tiêu |
|---|---:|---:|---:|
| kimphung | 40 | 143 | 43 |
| thuydung | 45 | 157 | 50 |
| huyenny | 45 | 157 | 49 |
| ngocdiep | 58 | 157 | 55 |

Các lần đo quá khứ và nhật ký là dữ liệu giả lập. Không phải dự báo cân nặng. Mỗi tài khoản có 5 nhật ký, 7 kế hoạch, 5 lần đo, 1 mục tiêu luyện tập và 1 mục tiêu cân nặng. Thư viện cơ bản hoạt động offline; cache API ban đầu trống.

## Bản sửa cuộn trang
Hỗ trợ con lăn trên ô nhập, nhãn, biểu đồ và bảng; kiểm thử bằng `python gui_scroll.py`.

## Nâng cấp trợ lý luyện tập cá nhân
- Tổng quan: các nút Bắt đầu luyện tập, Điều chỉnh lịch, Báo cáo tuần, Thành tích; chuỗi ngày hoạt động tính từ nhật ký, chấp nhận hôm qua nếu hôm nay chưa tập. Không yêu cầu tập liên tục, ngày nghỉ vẫn cần thiết.
- Bắt đầu luyện tập: chọn kế hoạch hôm nay chưa hoàn thành, tự đánh giá tình trạng, bắt đầu đồng hồ thực tế (monotonic), tạm dừng/tiếp tục, chọn cường độ và xác nhận lưu nhật ký. Không tính thời gian tạm dừng; tối thiểu 60 giây. Không tự ghi nhận khi thoát hoặc chưa xác nhận. Mệt/đau: không bắt đầu; BMI thấp: xác nhận được chuyên gia cho phép vận động nhẹ, chỉ bài nhẹ và tối đa 10 phút. Đây không phải công cụ đánh giá y khoa.
- Điều chỉnh lịch: đề xuất tối đa 3 buổi không có nhật ký trong 7 ngày qua, sang ngày trống trong 7 ngày tiếp theo, tránh ngày liền kề lịch đã có. Không tự ghi đè, không chuyển buổi đã tập một phần. Chỉ áp dụng khi chọn và xác nhận; không tăng thời lượng.
- Báo cáo tuần: so sánh 7 ngày gần nhất (gồm hôm nay) với 7 ngày liền trước; hoàn thành kế hoạch dùng số phút khớp ngày/môn/bài, giới hạn mỗi kế hoạch ở số phút dự kiến. Chênh lệch cân nặng cần ít nhất hai lần đo trong kỳ. Số buổi là số bản ghi nhật ký.
- Thành tích: buổi đầu tiên, 100 phút tích lũy, 3 ngày hoạt động, đạt mục tiêu. Tính lại từ dữ liệu thật đang lưu, không tạo thêm nhật ký.
- Xuất CSV: menu FITORA > Xuất CSV, chọn nhật ký/kế hoạch/chỉ số cơ thể/tiến độ mục tiêu/báo cáo tổng hợp, 7 ngày/30 ngày/toàn bộ/tùy chọn ngày. Mục tiêu riêng lọc theo ngày bắt đầu, tiến độ tính toàn khoảng mục tiêu; báo cáo tổng hợp có các mục tiêu giao với kỳ xuất và số phút trong kỳ. UTF-8 BOM, không xuất mật khẩu, email, mã nội bộ hay dữ liệu người khác. Dùng Excel để lưu trữ/phân tích hoặc chia sẻ tự nguyện với huấn luyện viên.
- Sao lưu: khi đăng nhập và kiểm tra mỗi phút khi ứng dụng mở, tạo tối đa một bản ZIP/ngày trong data/backups (hoặc sample_data/backups); menu Sao lưu dữ liệu cập nhật bản của ngày hiện tại. Bản sao lưu chứa toàn bộ JSON cục bộ gồm bốn hồ sơ và mật khẩu băm, không mã hóa; không chia sẻ. Đóng ứng dụng trước khi khôi phục thủ công, sao chép dữ liệu hiện tại sang nơi an toàn trước khi giải nén. Không chạy nền khi ứng dụng đóng.
- Module mới: automation.py (nghiệp vụ), personal_ui.py (giao diện), test_automation.py, gui_automation.py. Kiểm thử đồng hồ dùng thời gian mô phỏng, GUI Linux/Xvfb. Cần nghiệm thu Windows/EXE và API thực tế.

### Nhắc lịch hôm nay
Chỉ nhắc các kế hoạch cá nhân chưa hoàn thành trong ngày. Khi ghi nhật ký, số bài còn lại tự cập nhật. Không nhắc nếu đã hoàn thành toàn bộ.

### Giới hạn đồng hồ luyện tập
Đồng hồ dừng ở thời lượng còn thiếu của kế hoạch, không tính thời gian tạm dừng và không cho tiếp tục khi đủ thời lượng. Người dùng xác nhận lưu nhật ký. Tỷ lệ hoàn thành kế hoạch và mục tiêu tối đa 100%; thời lượng thực tế lịch sử và nhập thủ công vẫn được giữ nguyên. Với buổi vận động nhẹ có giới hạn an toàn, giới hạn thấp hơn vẫn được áp dụng.

- Tổng quan: hai thẻ tiến độ hôm nay và 7 ngày gần nhất; chỉ tính phút khớp kế hoạch, không hiển thị thanh khi không có lịch.

## Nâng cấp thuật toán tạo lịch
Chọn ngày bắt đầu, số phút rảnh mỗi ngày (5–45), dụng cụ và ngày rảnh (1–7 tính từ ngày bắt đầu). Lịch đề xuất tối đa 3 ngày tập trong 7 ngày, tránh ngày đã có lịch và ngày liền kề; có thể ít hơn nếu lịch bận. Ưu tiên sở thích, mục tiêu, nhóm cơ khác nhau và bài ít lặp trong lịch sử 28 ngày. Không tự tăng thời lượng; giới hạn theo trình độ và lịch sử. Khởi động/thả lỏng là các dòng kế hoạch riêng, nằm trong tổng phút mỗi ngày; thực hiện theo thứ tự xem trước. BMI thấp chỉ đề xuất vận động nhẹ sau xác nhận chuyên gia, tối đa 10 phút/ngày. Danh mục ngoại tuyến tăng từ 18 lên 54 bài; tự tạo lịch chỉ sử dụng danh mục đã chọn lọc, không tự lấy bài API chưa xác định mức độ. Không phải chỉ định y tế.

## Cập nhật giao diện
Bốn nút Tổng quan chia 2 × 2, thanh tiến độ và đồng hồ bo tròn. Điều chỉnh lịch liệt kê cả bài quá hạn tập dở; tìm tối đa 3 đề xuất trong 30 ngày tới, giữ ngày nghỉ. Nếu chuyển phần thiếu, kế hoạch cũ được rút về số phút đã thực hiện và tạo bản ghi mới cho phần còn thiếu; nhật ký không đổi.

## Bố cục Tổng quan mới
Tách các nhóm chức năng, tăng khoảng cách, chuyển chỉ số cá nhân xuống dưới biểu đồ; kỷ lục xem trong Thành tích. Cuộn trang để xem phần dưới. Kiểm thử 76 ca nghiệp vụ và GUI tiến độ/cuộn trên Linux.

### Cập nhật bố cục co giãn
Menu tối giản giữ nguyên: Xuất CSV, Sao lưu dữ liệu, Thoát. Đổi mật khẩu và Đăng xuất nằm trong hồ sơ cá nhân. Điều hướng và nút thao tác có chiều cao tối thiểu theo font; nút tạo lịch dùng cột riêng theo độ rộng chữ; biểu đồ tăng chiều cao tối thiểu và giãn trong vùng cuộn. Kiểm thử `gui_layout.py` tại 3 kích thước và 2 mức scaling trên Linux/Xvfb; chưa nghiệm thu DPI trên Windows.
