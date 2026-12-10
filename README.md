<div align="center">

# Autonomous Research Agent

**Agent AI tự nghiên cứu một chủ đề: tự lên kế hoạch tìm kiếm, đọc nguồn trên web, đối chiếu thông tin và viết báo cáo Markdown có trích dẫn.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Agentic AI](https://img.shields.io/badge/Agentic%20AI-ReAct-6E40C9)
![Gemini](https://img.shields.io/badge/LLM-Gemini%20%7C%20OpenAI-8E75B2?logo=googlegemini&logoColor=white)
![Rich CLI](https://img.shields.io/badge/CLI-Rich-1F6FEB)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## Mục lục

- [Giới thiệu](#giới-thiệu)
- [Tính năng](#tính-năng)
- [Cách agent hoạt động](#cách-agent-hoạt-động)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Cài đặt](#cài-đặt)
- [Cấu hình](#cấu-hình)
- [Sử dụng](#sử-dụng)
- [Báo cáo đầu ra](#báo-cáo-đầu-ra)
- [Kiểm thử](#kiểm-thử)
- [Hạn chế và hướng phát triển](#hạn-chế-và-hướng-phát-triển)
- [Tác giả](#tác-giả)
- [Giấy phép](#giấy-phép)

---

## Giới thiệu

Khác với chatbot chỉ trả lời từ kiến thức có sẵn, **Autonomous Research Agent** là một agent theo mô hình **Agentic AI**: nhận một câu hỏi nghiên cứu, **tự quyết định** bước tiếp theo, **tự gọi công cụ** để lấy dữ liệu thật trên Internet, và chỉ dừng khi đã tổng hợp xong báo cáo.

Agent được xây dựng từ đầu bằng Python theo vòng lặp **ReAct (Reasoning + Acting)**, không dùng framework agent có sẵn, để thể hiện rõ cơ chế suy luận và hành động bên trong.

Dự án được thực hiện trong khuôn khổ **Nhiệm vụ 15** học phần Kiến tập doanh nghiệp (HKDN), Trường Đại học Giao thông vận tải TP.HCM (UTH): *triển khai một dự án nhỏ liên quan đến Agentic AI*.

---

## Tính năng

| Tính năng | Mô tả |
|---|---|
| **Vòng lặp ReAct** | Mỗi bước gồm *Thought* (suy nghĩ) → *Action* (gọi công cụ) → *Observation* (kết quả), lặp đến khi lưu báo cáo. |
| **Ba công cụ** | `web_search` tìm kiếm web, `fetch_web_content` đọc nội dung trang, `save_report_to_file` lưu báo cáo. |
| **Guardrails** | Prompt hệ thống yêu cầu đối chiếu tối thiểu 3 nguồn, không bịa thông tin, trích dẫn URL cho mọi nhận định, giới hạn số bước tra cứu. |
| **Tự sửa sai** | Khi link lỗi (404, chặn bot) hoặc Action sai cú pháp, lỗi được đưa lại làm *Observation* để agent tự chọn hướng khác. |
| **Nhiều nhà cung cấp LLM** | Google Gemini hoặc OpenAI, chọn qua `.env` hoặc tham số dòng lệnh. |
| **Chịu lỗi API** | Tự thử lại khi máy chủ quá tải (503). Nếu thiếu API key hoặc API lỗi hẳn, chuyển sang *chế độ mô phỏng* để vẫn chạy hết quy trình. |
| **Giao diện dòng lệnh trực quan** | Dùng thư viện Rich: mỗi bước Thought / Action / Observation hiển thị trong khung màu riêng; xem trước báo cáo ngay trên terminal. |

---

## Cách agent hoạt động

```mermaid
flowchart TD
    U["Người dùng nhập chủ đề"] --> T["Thought<br/>LLM phân tích: đã đủ dữ liệu chưa?"]
    T --> A{"Action<br/>chọn 1 công cụ"}
    A -->|web_search| S["Tìm kiếm DuckDuckGo"]
    A -->|fetch_web_content| F["Đọc và làm sạch nội dung trang"]
    A -->|save_report_to_file| R["Lưu báo cáo .md<br/>vào reports/"]
    S --> O["Observation<br/>kết quả được nối vào lịch sử"]
    F --> O
    O --> T
    R --> E["Kết thúc và xem trước báo cáo"]
```

Ví dụ một bước agent sinh ra:

```text
Thought: Tôi cần số liệu thị phần xe máy điện tại Việt Nam, nên tìm từ các nguồn báo chí uy tín.
Action:  web_search(query="thị phần xe máy điện Việt Nam 2025")
Observation: [{"title": "...", "url": "https://...", "snippet": "..."}, ...]
```

Nếu đến bước cuối mà agent vẫn chưa lưu báo cáo, engine nhắc LLM tổng hợp và gọi `save_report_to_file` ngay.

---

## Công nghệ sử dụng

| Thành phần | Thư viện / dịch vụ |
|---|---|
| Ngôn ngữ | Python 3.10+ |
| Mô hình ngôn ngữ | `google-genai` (Gemini), `openai` |
| Tìm kiếm web | `duckduckgo_search`, dự phòng đọc trang HTML của DuckDuckGo |
| Đọc nội dung trang | `httpx`, `beautifulsoup4` |
| Giao diện dòng lệnh | `rich` |
| Cấu hình | `python-dotenv` |
| Kiểm thử | `unittest` (thư viện chuẩn) |

---

## Cấu trúc thư mục

```text
autonomous-research-agent/
├── src/
│   ├── agent/
│   │   ├── prompt.py          # Prompt hệ thống: vai trò, công cụ, guardrails, bố cục báo cáo
│   │   └── react_engine.py    # Vòng lặp ReAct, phân tích Action, gọi công cụ, tự sửa sai
│   ├── llm/
│   │   └── provider.py        # LLMClient: Gemini / OpenAI / chế độ mô phỏng, thử lại khi lỗi
│   ├── tools/
│   │   ├── search.py          # web_search
│   │   ├── fetcher.py         # fetch_web_content
│   │   └── reporter.py        # save_report_to_file
│   ├── config.py              # Đọc biến môi trường
│   └── cli.py                 # Giao diện dòng lệnh Rich
├── tests/
│   ├── test_tools.py          # Kiểm thử các công cụ
│   └── test_agent.py          # Kiểm thử phân tích Action và chạy agent
├── reports/                   # Báo cáo Markdown do agent tạo ra
├── run_research.py            # Điểm chạy chính
├── requirements.txt
└── LICENSE
```

---

## Cài đặt

**Yêu cầu:** Python 3.10 trở lên, kết nối Internet, API key của Gemini hoặc OpenAI.

```bash
# 1. Tải mã nguồn
git clone https://github.com/AuNguyen365/autonomous-research-agent.git
cd autonomous-research-agent

# 2. Tạo và kích hoạt môi trường ảo
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Cài thư viện
pip install -r requirements.txt
```

---

## Cấu hình

Tạo file `.env` ở thư mục gốc dự án:

```ini
# Cần ít nhất một key, ứng với nhà cung cấp đang dùng
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

LLM_PROVIDER=gemini            # gemini hoặc openai
LLM_MODEL=gemini-2.5-flash     # ví dụ: gemini-2.5-flash, gpt-4o-mini
MAX_ITERATIONS=8               # số bước ReAct tối đa
REPORTS_DIR=reports            # thư mục lưu báo cáo
```

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `GEMINI_API_KEY` | (trống) | Lấy tại [Google AI Studio](https://aistudio.google.com/apikey). |
| `OPENAI_API_KEY` | (trống) | Lấy tại [OpenAI Platform](https://platform.openai.com/api-keys). |
| `LLM_PROVIDER` | `gemini` | Nhà cung cấp LLM. |
| `LLM_MODEL` | `gemini-flash-latest` | Tên model. |
| `MAX_ITERATIONS` | `8` | Giới hạn số bước để tránh tốn tài nguyên. |
| `REPORTS_DIR` | `reports` | Nơi lưu báo cáo. |

> **Lưu ý:** không commit file `.env` lên GitHub. Nếu không có API key hợp lệ, agent tự chạy ở chế độ mô phỏng (xem [Hạn chế](#hạn-chế-và-hướng-phát-triển)).

---

## Sử dụng

**Chế độ hỏi đáp:** chạy rồi nhập chủ đề khi được hỏi.

```bash
python run_research.py
```

**Truyền chủ đề trực tiếp:**

```bash
python run_research.py --topic "Tác động của AI tạo sinh đến ngành y tế năm 2026"
```

| Tham số | Viết tắt | Mặc định | Ý nghĩa |
|---|---|---|---|
| `--topic` | `-t` | hỏi khi chạy | Chủ đề hoặc câu hỏi nghiên cứu |
| `--provider` | `-p` | `LLM_PROVIDER` | `gemini` hoặc `openai` |
| `--model` | `-m` | `LLM_MODEL` | Tên model |
| `--max-steps` | | `MAX_ITERATIONS` | Số bước ReAct tối đa |

**Dùng trong code Python:**

```python
from src.llm import LLMClient
from src.agent import ReActEngine

llm = LLMClient(provider="gemini", model="gemini-2.5-flash")
agent = ReActEngine(llm_client=llm, max_iterations=8)

result = agent.run(research_topic="Xu hướng xe điện và hạ tầng sạc tại Việt Nam")
print(result["success"], result["report_filename"], result["total_steps"])
```

---

## Báo cáo đầu ra

Mỗi báo cáo được lưu thành một file `.md` trong `reports/` với bố cục cố định:

1. **Tóm tắt điều hành:** 3–5 ý kết luận chính
2. **Bối cảnh và thực trạng**
3. **Phân tích chi tiết và dữ liệu cốt lõi:** có bảng so sánh nếu có số liệu
4. **Đánh giá và xu hướng tương lai**
5. **Nguồn tham khảo:** danh sách URL đã dùng

Báo cáo mẫu: [`reports/bao_cao_nghien_cuu_y_te_ai_2026.md`](reports/bao_cao_nghien_cuu_y_te_ai_2026.md), về tác động của AI đến ngành y tế năm 2026.

---

## Kiểm thử

```bash
python -m unittest discover tests
```

Bộ kiểm thử gồm 7 test case: kiểm tra từng công cụ (tìm kiếm, đọc trang, lưu file), kiểm tra phân tích cú pháp `Action`, và chạy trọn một vòng agent ở chế độ mô phỏng.

> **Lưu ý:** `test_agent_mock_run` chạy agent với chủ đề *"Nghiên cứu thị trường AI"* và ghi vào `reports/`, nên sẽ ghi đè file `reports/nghiên_cứu_thị_trường_ai.md` nếu đã có. Nên sao lưu thư mục `reports/` trước khi chạy test.

---

## Hạn chế và hướng phát triển

- **Chế độ mô phỏng:** khi thiếu API key hoặc API lỗi, agent vẫn tìm kiếm web thật nhưng báo cáo được dựng từ khung mẫu và các đoạn trích tìm được, không do LLM viết. Chế độ này dùng để minh họa quy trình, không thay cho phân tích thật.
- Kết quả tìm kiếm phụ thuộc DuckDuckGo; một số trang chặn bot nên `fetch_web_content` có thể không đọc được.
- Lịch sử hội thoại được nối dần vào prompt, nên chủ đề dài có thể tốn nhiều token.
- Hướng phát triển: thêm bộ nhớ dài hạn, chạy song song nhiều truy vấn, xuất báo cáo PDF/Word, giao diện web.

---

## Tác giả

**Nguyễn Phan Hải Âu** – Sinh viên ngành Công nghệ thông tin, Trường Đại học Giao thông vận tải TP.HCM
GitHub: [@AuNguyen365](https://github.com/AuNguyen365)

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE).
