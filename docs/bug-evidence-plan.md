# Phân tích: thu bằng chứng khi ghi bug (web, mobile, backend, desktop)

Ngày 2027-01-02. Trạng thái: đã làm cả ba đợt. Script web và iOS Simulator đã chạy thử thật; Android chỉ có unit test vì máy thiếu `adb`. Khác đề xuất: video Android quá 180 giây được giữ thành nhiều đoạn, không nối.

## Kết luận

Đã có skill ghi bug (`qa-report-bug`) và nó dùng được cho web. Phần còn thiếu là **thu** bằng chứng: skill giả định tester đã có sẵn log, HAR, ảnh. Không nên thêm skill mới; nên bổ sung hướng dẫn và công cụ thu vào `qa-report-bug`.

## Hiện có

| Việc | Công cụ |
|---|---|
| Viết report: bước, kỳ vọng, thực tế, severity | `assets/bug-report.md` |
| Khoanh vùng client, server, database | `references/investigation.md` |
| Request lỗi và chậm từ file HAR | `har_summary.py` (tester tự export HAR) |
| Che token, mật khẩu, email trong text, HAR, ảnh | `mask_evidence.py` |
| Transcript request/response của API | `api_check.py --out` (thuộc `qa-test-api-database`) |
| Gửi Redmine, Jira kèm file | `send_bug.py --attach` |

## Còn thiếu

1. Không có hướng dẫn quay video, ghi console hay log thiết bị cho bất kỳ nền tảng nào.
2. Các bước tái hiện do người nhớ lại, không lấy từ phiên thao tác.
3. Template chỉ có một mục `Evidence` tự do: không buộc ghi thời điểm kèm múi giờ, request ID, trình duyệt hay thiết bị, vai trò tài khoản.
4. **Rủi ro lộ dữ liệu:** `send_bug.py` gửi file nhị phân nguyên trạng. Video và file trace không che được; trace chứa request, header và DOM nên có thể mang theo token.

## Theo nền tảng

| Nền tảng | Video | Log | Request/response | Các bước |
|---|---|---|---|---|
| Web, agent điều khiển | Playwright CLI `video-start`, `video-stop` (WebM) | `console` | `requests`, `request <n>`; trace | chính các lệnh agent đã chạy |
| Web, tester thao tác tay | quay màn hình của hệ điều hành, hoặc trình duyệt Playwright có ghi | DevTools Console | DevTools export HAR | DevTools Recorder, hoặc script ghi (bên dưới) |
| Backend, API | không cần | `docker logs --since`, `kubectl logs --since`, file log, lọc theo request ID | `curl -i`, `api_check.py --out` | lệnh `curl` chạy lại được; dòng database bằng `db_query.py` |
| Android | `adb shell screenrecord` (tối đa 180 giây) | `adb logcat`, `adb bugreport` | proxy hoặc log của app | tester ghi, agent đối chiếu thời gian với logcat |
| iOS Simulator | `xcrun simctl io booted recordVideo` | `xcrun simctl spawn booted log stream` | proxy hoặc log của app | như Android |
| iPhone thật | QuickTime hoặc quay màn hình trên máy | Console.app, Xcode | proxy | tester ghi |
| Desktop | `screencapture -v` (macOS), `ffmpeg` | log của app, crash report | proxy nếu app gọi API | tester ghi |

Đã xác nhận qua tài liệu: lệnh của Playwright CLI (tên lệnh có thể khác theo phiên bản) và giới hạn 180 giây của `screenrecord`; `simctl io recordVideo` có trong trợ giúp của Xcode trên máy này (video mặc định là HEVC, nên thêm `--codec=h264` để trình duyệt mở được). Các lệnh còn lại viết theo hiểu biết chung, cần chạy thử trước khi đưa vào skill. Máy này không có `adb` và Playwright.

## Đề xuất

### Đợt 1: hướng dẫn và template (không thêm dependency)

- `references/capture-web.md`, `capture-api.md`, `capture-mobile.md`, `capture-desktop.md`: lệnh thu theo bảng trên. Skill chọn theo `App types` trong profile.
- Thêm bước trong `SKILL.md`: **bật ghi trước khi tái hiện**, tắt sau khi lỗi xảy ra.
- Template: mục `Evidence` thành bảng `File | Loại | Thời điểm (múi giờ) | Cho thấy gì`; thêm dòng `Request ID`, `Device / browser`, `Account role`.
- `send_bug.py`: từ chối video, trace, zip trừ khi tester xác nhận đã xem (`--reviewed`).

### Đợt 2: script ghi phiên cho web

`record_session.py <url>` mở trình duyệt Playwright, tester thao tác tay rồi đóng cửa sổ. Kết quả: video, HAR, console log và danh sách thao tác. HAR đi qua `mask_evidence.py` và `har_summary.py`.

Lưu ý: trace của Playwright chỉ ghi thao tác do code điều khiển, không ghi cú click của người. Danh sách bước phải lấy bằng listener trong trang, và không được ghi giá trị ô mật khẩu. Cần cài Playwright (hỏi trước khi cài).

### Đợt 3: script ghi cho mobile

`record_device.py start|stop` bọc `screenrecord`/`logcat` và `simctl`, tự nối đoạn video khi quá 180 giây. Chỉ làm khi team thật sự test mobile.

## Nguyên tắc dữ liệu

- Tái hiện bằng tài khoản test và dữ liệu test, vì video không che được.
- File gốc chưa che nằm trong `3-output/evidence/` (git bỏ qua), chỉ bản đã che được gửi đi.
- Không ghi log production.

## Câu hỏi cần bạn trả lời

Team chủ yếu để tester thao tác tay, hay để agent tự tái hiện? Nếu tay, đợt 2 đáng làm sớm. Nếu agent, đợt 1 đã đủ cho web.

## Nguồn

- [Playwright CLI: video](https://playwright.dev/agent-cli/commands/video-recording), [tracing](https://playwright.dev/agent-cli/commands/tracing)
- [Giới hạn 3 phút của screenrecord](https://maestro.dev/blog/fixing-androids-3-minute-screen-recording-limitation)
