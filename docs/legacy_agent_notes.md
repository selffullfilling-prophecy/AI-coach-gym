# Legacy Agent Notes

File nay thay the tai lieu lich su `Migrating Agent to OpenAI.md`.

Noi dung cu la ban ghi hoi thoai ve prototype agent/OpenAI va Taekwondo. Phan do khong con mo ta luong production hien tai cua ung dung.

## Trang Thai Hien Tai

- Ung dung production hien tai la Reflex app cho bai tap hit dat.
- LLM/VLM integration hien tai nam trong `push_up/feedback_graph.py`.
- Provider hien tai dung NVIDIA OpenAI-compatible API, khong phai agent loop rieng trong `src/agent.py`.
- Rule engine van la nguon quyet dinh loi va diem.

## Khi Nao Can Xem Lai Phan Legacy

Chi can quan tam neu du an quay lai huong:

- agent tool-calling rieng;
- OpenAI API truc tiep thay vi NVIDIA endpoint;
- phan tich Taekwondo prototype cu.

Voi roadmap hien tai, hay doc `implementation_plan.md` va `LLM_FEEDBACK_NVIDIA_LANGGRAPH.md` thay cho file legacy nay.
