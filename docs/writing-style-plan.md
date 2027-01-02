# Báo cáo: giảm văn "AI slop" trong tài liệu do skill sinh ra

Ngày 2027-01-02. Trạng thái: đã làm cả hai bước (file văn phong, `check_prose.py` và test). Chưa đo trước/sau trên tài liệu do agent sinh ra. Bổ sung sau: setup có thể tải thêm một skill viết bên thứ ba (ghim commit và checksum, hỏi trước khi tải), nên mục "Không nên làm" chỉ còn nghĩa là không bắt buộc phụ thuộc.

## Kết luận

Có cách, và nên làm gọn: một file văn phong ngắn dùng chung, một script soát lỗi máy đếm được, và một lượt đọc lại trước khi giao. Không cần thêm dependency, không cần gọi model thứ hai.

## Hiện trạng

- Tìm trong `skills/`, `tools/`, `docs/` không thấy hướng dẫn văn phong nào. Chỗ gần nhất là `release-report.md`: "three to five sentences a reader outside the team understands".
- Template đã khóa cấu trúc (heading, bảng), nên phần dễ thành slop là các ô viết tự do: tóm tắt release report, UAT sign-off, mô tả bug, ghi chép exploratory, test plan và strategy.
- Chưa đo trên output thật. Nhận định trên dựa vào template và hướng dẫn, chưa dựa vào tài liệu đã sinh.

## Slop trông thế nào trong tài liệu QA

| Slop | Nên viết |
|---|---|
| Nhìn chung, hệ thống hoạt động khá ổn định, tuy nhiên vẫn còn một số vấn đề cần được lưu ý. | 42/45 case pass. 3 case fail ở thanh toán bằng thẻ, trong đó BUG-12 (major) chưa sửa. |
| Quá trình kiểm thử đã được thực hiện một cách toàn diện. | Đã test đăng nhập và thanh toán trên Chrome. Chưa test Safari và mobile. |
| The login feature exhibits unexpected behavior that may significantly impact user experience. | Login with a correct password returns HTTP 500. Reproduced 3/3 on staging. |

Điểm chung: câu slop không có con số, không có tên, không cho người đọc biết phải làm gì. Đổi từ ngữ không chữa được việc thiếu dữ kiện.

## Đề xuất, ba lớp

### 1. File văn phong dùng chung (tác dụng lớn nhất)

`skills/qa-setup-project/assets/writing-style.md`, được setup chép vào `qa/shared/writing-style.md`. Team sửa được, giống `glossary.md`. Giữ dưới khoảng 40 dòng:

1. Câu đầu là kết luận hoặc kết quả, không mở bài.
2. Mỗi nhận định đi kèm dữ kiện: số, ID, bước, môi trường. Không có dữ kiện thì ghi "chưa kiểm tra".
3. Nói rõ cái chưa test.
4. Bỏ câu mà xóa đi người đọc không mất gì: câu kết lặp lại, câu dẫn, lời khen.
5. Không dùng từ đệm ("một cách toàn diện", "đóng vai trò quan trọng", "comprehensive", "robust", "seamless").
6. Một thuật ngữ cho một thứ, theo `glossary.md`.
7. Văn xuôi cho lập luận, bảng và gạch đầu dòng cho danh sách. Không in đậm giữa câu, không emoji.
8. Người đọc là khách hàng: nói ảnh hưởng trước, chi tiết kỹ thuật sau.
9. Tiếng Việt viết như người Việt nói trong công việc, không dịch từng chữ từ tiếng Anh.

Mỗi `SKILL.md` có tài liệu cho người đọc thêm một dòng: đọc file này trước khi viết, đọc lại bản nháp theo nó trước khi giao. Project chưa setup thì đọc bản trong `assets`.

Kèm 3 đến 4 cặp ví dụ trước/sau như bảng trên. Ví dụ cụ thể giúp model hơn danh sách cấm dài.

### 2. Script soát `tools/qa/check_prose.py`

Chỉ bắt thứ máy đếm chắc được:

- cụm đệm tiếng Anh và tiếng Việt (danh sách trong `writing-style.md`, team thêm bớt được);
- dấu gạch ngang dài, emoji, in đậm giữa câu;
- khuôn "không chỉ X mà còn Y", "not X but Y";
- từ mơ hồ ("một số", "nhiều", "significant") trong câu không có con số.

Script chỉ cảnh báo kèm số dòng, không chặn, vì "một số" đôi khi đúng. Bỏ qua code block và nội dung trích từ log. Cỡ khoảng 100 dòng Python, thêm unit test.

### 3. Lượt đọc lại

Agent chạy script, sửa những chỗ đáng sửa bằng cách viết lại cả câu, thiếu dữ kiện thì hỏi hoặc ghi "chưa kiểm tra". Tuyệt đối không bịa số để câu nghe cụ thể hơn: đây là rủi ro chính khi ép model "viết cụ thể".

## Không nên làm

- Phụ thuộc `humanizer` hay `master-writer`: đó là skill cài riêng trên máy, người dùng plugin không có. `humanizer` theo giấy phép MIT nên có thể mượn ý và ghi nguồn. Cả hai cũng nhắm văn xuôi chung, dài hơn mức tài liệu QA cần.
- Dùng công cụ "phát hiện AI": không đáng tin và không phải mục tiêu. Mục tiêu là người đọc nắm được việc.
- Thêm Vale hoặc linter ngoài: thêm một binary phải cài, trong khi nhu cầu nhỏ.

## Cách đo

Sinh release report và bug report từ cùng một bộ dữ liệu, trước và sau khi thêm file văn phong. So số cảnh báo của script, rồi bạn đọc hai bản và chọn. Script chỉ đo triệu chứng; người đọc mới quyết định.

## Thứ tự triển khai

1. File văn phong và dòng tham chiếu trong các `SKILL.md`. Làm xong thì đo thử.
2. Script và test, nếu bản đo ở bước 1 vẫn còn lỗi lặp lại.

## Nguồn

Đọc qua tóm tắt kết quả tìm kiếm, chưa mở từng bài. Nguồn tiếng Việt mỏng, chủ yếu là blog.

- [Slop Guard: prose linter](https://eric-tramel.github.io/blog/2026-02-18-slop-guard): soát cả khuôn câu lặp, không chỉ từ cấm.
- [Deslopping AI prose (Anaconda)](https://www.anaconda.com/blog/deslopping-ai-prose)
- [Two-layer validator for LLM output](https://dev.to/dumebii/how-to-stop-ai-slop-in-production-a-two-layer-validator-for-llm-output-2026-56fj)
- [AI viết content tiếng Việt tự nhiên](https://findskill.ai/vi/blog/ai-viet-content-tieng-viet-tu-nhien/)
- Trong máy: `~/.claude/skills/humanizer/SKILL.md`, `~/.claude/skills/master-writer/anti-ai.md`.
