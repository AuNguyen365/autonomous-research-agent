# 🤖 Autonomous Research Agent (Chuyên viên Nghiên cứu & Phân tích Cấp cao)

Hệ thống **Autonomous Research Agent** sử dụng mô hình Agentic Workflow với vòng lặp **ReAct (Reasoning + Acting)**. Agent tự động tiếp nhận một chủ đề hoặc câu hỏi nghiên cứu phức tạp, tự lập kế hoạch tra cứu web, thu thập dữ liệu đa chiều từ nhiều nguồn, đối chiếu thông tin và tổng hợp thành một báo cáo chuyên sâu bằng Markdown.

---

## 🚀 Tính năng nổi bật

- **ReAct Loop (Thought -> Action -> Observation):** Suy luận minh bạch từng bước trước khi hành động.
- **Tập công cụ tích hợp (Built-in Tools):**
  1. `web_search(query: str) -> list[dict]`: Tìm kiếm bài viết, tài liệu liên quan trên Internet (DuckDuckGo API + HTML fallback scraper).
  2. `fetch_web_content(url: str) -> str`: Cào và bóc tách văn bản sạch từ bài viết.
  3. `save_report_to_file(filename: str, content: str) -> bool`: Tự động lưu báo cáo Markdown chuyên nghiệp vào thư mục `reports/`.
- **Hỗ trợ đa mô hình LLM:** Kết nối Google Gemini (`gemini-2.5-flash`, `gemini-1.5-pro`) hoặc OpenAI (`gpt-4o`, `gpt-4o-mini`).
- **Giao diện CLI Rich độc đáo:** Hiển thị trực quan từng bước Thought (tím), Action (xanh lá), Observation (xanh dương) và xem trước Markdown trực tiếp trên Terminal.
- **Guardrails & Self-Correction:** Tự động sửa sai khi gặp link lỗi (404/bot block), đối chiếu tối thiểu 3 nguồn uy tín, trích dẫn URL minh bạch và giới hạn số bước tra cứu tối đa.

---

## 📁 Cấu trúc dự án

```
d:\HKDN\Nhiem_vu_15\
├── .env.example              # Mẫu cấu hình API Key và tham số môi trường
├── requirements.txt          # Thư viện phụ thuộc
├── README.md                 # Hướng dẫn sử dụng
├── reports/                  # Thư mục chứa các báo cáo Markdown được xuất ra
├── src/
│   ├── __init__.py
│   ├── config.py             # Quản lý cấu hình & đường dẫn
│   ├── tools/                # Định nghĩa các công cụ tra cứu & lưu báo cáo
│   │   ├── search.py         # web_search
│   │   ├── fetcher.py        # fetch_web_content
│   │   └── reporter.py       # save_report_to_file
│   ├── llm/                  # Kết nối mô hình LLM (Gemini / OpenAI / Mock)
│   │   └── provider.py
│   ├── agent/                # Động cơ ReAct & Prompt hệ thống
│   │   ├── prompt.py         # Quy tắc & Bố cục báo cáo Markdown chuẩn
│   │   └── react_engine.py   # Vòng lặp ReAct, phân tích Action & tự sửa sai
│   └── cli.py                # Giao diện dòng lệnh Rich UI
├── run_research.py           # File chạy chính
└── tests/                    # Bộ kiểm thử đơn vị & tích hợp
    ├── test_tools.py
    └── test_agent.py
```

---

## 🛠️ Cài đặt & Cấu hình

### 1. Cài đặt thư viện
```bash
pip install -r requirements.txt
```

### 2. Cấu hình file `.env`
Tạo file `.env` từ file mẫu `.env.example`:
```bash
cp .env.example .env
```
Cập nhật API Key trong `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
MAX_ITERATIONS=8
```

---

## 💻 Hướng dẫn sử dụng

### 1. Chạy nghiên cứu tương tác (Interactive CLI)
```bash
python run_research.py
```
Nhập chủ đề nghiên cứu khi được yêu cầu.

### 2. Chạy với tham số dòng lệnh
```bash
python run_research.py --topic "Tác động của trí tuệ nhân tạo tạo sinh đến ngành y tế năm 2026" --provider gemini --model gemini-2.5-flash
```

### 3. Sử dụng trực tiếp trong code Python (Programmatic Usage)
```python
from src.llm import LLMClient
from src.agent import ReActEngine

llm = LLMClient(provider="gemini", model="gemini-2.5-flash")
agent = ReActEngine(llm_client=llm, max_iterations=8)

result = agent.run(research_topic="Xu hướng xe điện và hạ tầng sạc tại Việt Nam")

print("Hoàn tất:", result["success"])
print("File báo cáo:", result["report_filename"])
```

---

## 🧪 Chạy Kiểm thử (Tests)

Chạy toàn bộ unit test kiểm tra các công cụ và ReAct engine:
```bash
python -m unittest discover tests
```
