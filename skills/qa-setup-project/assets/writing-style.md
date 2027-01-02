<!-- qa-skills writing-style 2.11.0 -->
# Writing style

For every sentence a person reads in a QA document. The team may change the rules and the phrase list.

## Rules
1. Start with the result or the conclusion, with no introduction.
2. Put a fact behind each claim: number, ID, step, environment. No fact: write `not checked`. Never invent a number to sound concrete.
3. Say what was not tested.
4. Delete a sentence the reader loses nothing without: recaps, lead-ins, praise.
5. One term for one thing, as in `glossary.md`.
6. Sentences for reasoning, tables and lists for lists. No bold inside a sentence, no emoji, no long dash.
7. Customer readers: effect first, technical detail after.
8. Vietnamese: write as people talk at work, not as a word-for-word translation from English.

## Examples
| Avoid | Write |
|---|---|
| Nhìn chung, hệ thống hoạt động khá ổn định, tuy nhiên vẫn còn một số vấn đề cần được lưu ý. | 42/45 case pass. 3 case fail ở thanh toán bằng thẻ, trong đó BUG-12 (major) chưa sửa. |
| Quá trình kiểm thử đã được thực hiện một cách toàn diện. | Đã test đăng nhập và thanh toán trên Chrome. Chưa test Safari và mobile. |
| The login feature exhibits unexpected behavior that may significantly impact users. | Login with a correct password returns HTTP 500. Reproduced 3/3 on staging. |

## Banned phrases
`check_prose.py` reads this list. One phrase per line, any case.

- comprehensive
- robust
- seamless
- leverage
- utilize
- delve
- crucial
- it is worth noting
- it's worth noting
- in today's
- in conclusion
- overall,
- một cách toàn diện
- đóng vai trò quan trọng
- đóng vai trò then chốt
- góp phần không nhỏ
- nhìn chung
- nói tóm lại
- không thể phủ nhận
- trong thế giới ngày nay
- trong bối cảnh hiện nay
- hãy cùng
- không ngừng nỗ lực
- đáng chú ý là
