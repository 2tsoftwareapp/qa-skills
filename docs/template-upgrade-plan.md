# Kế hoạch nâng cấp template

> Đợt 1 đến 4 đã làm trong 2.8.0. Đợt 5 (chạy trên dự án thật) chưa làm. Phần "Hiện trạng" mô tả bản 2.7.0.

## 1. Hiện trạng

Plugin có 20 file trong `skills/*/assets/`: 14 mẫu tài liệu, 5 file khởi tạo cho API và database, 1 file gitignore. Phần lớn rất ngắn (4 đến 41 dòng).

Điểm đang tốt, cần giữ: ngắn, điền nhanh, có ID nối case, kết quả và bug; review mù; không chứa dữ liệu thật.

Thiếu chung:

- Không có thông tin kiểm soát tài liệu: người viết, người duyệt, phiên bản, ngày. `test-plan.md` và `release-report.md` gửi khách thì đây là thiếu sót rõ nhất.
- Không có hướng dẫn điền và thang đo chung. Severity, priority, status được định nghĩa rải rác hoặc không định nghĩa.
- Không có mẫu tổng hợp số liệu (tỷ lệ pass, độ phủ, mật độ lỗi) theo cùng một cách tính.

## 2. Đánh giá từng mẫu

| Mẫu | Thiếu | Mức |
|---|---|---|
| testcases.md | Cột truy vết requirement/rule, loại test. Trường độ phủ đang nằm riêng trong analysis.md | Cao |
| bug-report.md | Module, build tách khỏi environment, tần suất ảnh hưởng, workaround, regression hay không, định nghĩa severity | Cao |
| test-plan.md | Kiểm soát tài liệu, vai trò và trách nhiệm, điều kiện tạm dừng và tiếp tục, tiêu chí đo được, phê duyệt | Cao |
| release-report.md | Người ký duyệt, so với kế hoạch, số liệu độ phủ và xu hướng lỗi, lỗi hoãn và lý do | Cao |
| analysis.md | Phi chức năng (hiệu năng, bảo mật, khả dụng, i18n), phụ thuộc, giả định, ngoài phạm vi | Trung bình |
| report.md (daily) | Tiến độ so với kế hoạch | Trung bình |
| execution-log.md | Vòng chạy, thời điểm, người chạy theo từng dòng, lý do blocked | Trung bình |
| retest.md | Phạm vi regression đã chọn và lý do | Thấp |
| session.md | Tóm tắt kết quả phiên, tỷ lệ thời gian test/điều tra/setup | Thấp |
| test-data.md | Độ nhạy cảm của dữ liệu, điều kiện tiên quyết, người chịu trách nhiệm dọn | Thấp |
| review.md | Kết luận đạt/không đạt và số phát hiện theo loại | Thấp |
| automation-backlog.md, learning-plan.md, profile.md, knowledge.md | Đủ dùng | Giữ nguyên |

## 3. Mẫu còn thiếu

| Mẫu mới | Dùng khi | Skill | Mức |
|---|---|---|---|
| traceability.md (RTM) | Khách yêu cầu chứng minh requirement nào đã test | write-test-cases | Cao |
| uat-signoff.md | Bàn giao, nghiệm thu | run-and-report-tests | Cao |
| performance-report.md | Kết quả load test: kịch bản, percentile, ngưỡng, kết luận | test-api-database | Trung bình |
| checklist-report.md | Kết quả bảo mật cơ bản, accessibility, tương thích, mobile | run-and-report-tests | Trung bình |
| test-strategy.md | Cách test chung cho cả dự án, plan theo sprint tham chiếu tới | write-test-cases | Thấp |

## 4. Nguyên tắc thiết kế

1. **Hai mức trong một mẫu:** phần lõi luôn điền, phần mở rộng đánh dấu `(optional)` và được xoá khi không dùng. Quy tắc hiện tại "ghi `none` vào mục trống" phải đổi cho phần optional, nếu không tài liệu hằng ngày sẽ đầy chữ `none`.
2. **Một bảng thuật ngữ chung** cho severity, priority, status, cách tính số liệu.
3. **Không phá script.** Các tên sau đang được đọc bằng code và không được đổi: cột `ID, Title, Priority, Layer, Preconditions and data, Steps, Expected result, Status`; bảng `Case | Result`; dòng `# tiêu đề` và `- Severity:` của bug report; dòng `- Tracker:` do `send_bug.py` thêm vào.
4. **Tham chiếu chuẩn có chọn lọc:** lấy cấu trúc tài liệu của ISO/IEC/IEEE 29119-3 và thuật ngữ ISTQB làm khung đối chiếu. Không chép nguyên văn, không tuyên bố "tuân thủ chuẩn".
5. Template của team trong `qa/templates/` vẫn ghi đè được; `check_setup.py` phải báo khi bản sao đã cũ.

## 5. Lộ trình

| Đợt | Nội dung | Phải sửa thêm | Xong khi |
|---|---|---|---|
| 1. Nền | Bảng thuật ngữ, quy ước optional, khối kiểm soát tài liệu | Quy tắc chung trong 8 SKILL.md | check.py và test đạt |
| 2. Lõi | testcases, bug-report, test-plan, release-report | check_testcases, import, export, check_setup, ví dụ trong references | File cũ 2.7.0 vẫn đọc được; export xlsx/docx đúng cột mới |
| 3. Mới | RTM, UAT sign-off | trace_coverage xuất RTM, triggers.json | Sinh RTM từ một feature mẫu |
| 4. Còn lại | Mức trung bình và thấp | SKILL.md, README, architecture | Đánh giá chọn skill vẫn đạt đủ |
| 5. Kiểm chứng | Chạy trọn một feature trên dự án thật | Chỉnh theo kết quả | Người test dùng được mà không phải sửa tay cấu trúc |

Phát hành thành 2.8.0 sau đợt 2 và 2.9.0 sau đợt 4.

## 6. Rủi ro

- **Mẫu dài ra, agent điền cho có.** Đối phó: phần optional, và đợt 5 đo trên dự án thật.
- **Cột mới làm lệch file test case cũ.** Đối phó: cột mới không bắt buộc; thêm test đọc file 2.7.0.
- **Tốn context của skill.** Template chỉ được đọc khi cần, SKILL.md giữ dưới 500 dòng.

## 7. Cần bạn quyết

1. Người đọc chính: nội bộ team hay khách hàng (quyết định có cần phê duyệt, kiểm soát phiên bản).
2. Ngôn ngữ tiêu đề mẫu: giữ tiếng Anh, hay thêm bản tiếng Việt / tiếng Nhật.
3. Có mẫu khách hàng hoặc công ty nào phải bám theo không.
