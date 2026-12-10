import os
import re
import logging
from typing import Optional
from src.config import Config

logger = logging.getLogger("ResearchAgent.LLM")

class LLMClient:
    """Unified LLM Client supporting Gemini, OpenAI, and Mock modes."""
    
    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None, api_key: Optional[str] = None):
        self.provider = (provider or Config.LLM_PROVIDER).lower()
        self.model = model or Config.LLM_MODEL
        self.api_key = api_key or (Config.GEMINI_API_KEY if self.provider == "gemini" else Config.OPENAI_API_KEY)
        
        self._init_client()

    def _init_client(self):
        if self.provider == "gemini":
            if not self.api_key:
                logger.warning("No GEMINI_API_KEY provided. LLM calls might fail unless fallback to mock mode.")
            try:
                from google import genai
                self._gemini_client = genai.Client(api_key=self.api_key)
                self._client_type = "google-genai"
            except ImportError:
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=self.api_key)
                    self._gemini_model = genai.GenerativeModel(self.model)
                    self._client_type = "google-generativeai"
                except Exception as e:
                    logger.error(f"Failed to initialize Gemini client: {e}")
                    self._client_type = "mock"
            except Exception as e:
                logger.error(f"Failed to initialize google-genai Client: {e}")
                self._client_type = "mock"

        elif self.provider == "openai":
            if not self.api_key:
                logger.warning("No OPENAI_API_KEY provided.")
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=self.api_key)
                self._client_type = "openai"
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                self._client_type = "mock"
        else:
            self._client_type = "mock"

    def _is_dummy_key(self, key: Optional[str]) -> bool:
        if not key:
            return True
        key_lower = key.strip().lower()
        return "your_" in key_lower or "api_key" in key_lower or key_lower in ("", "placeholder")

    def generate(self, prompt: str, system_instruction: Optional[str] = None, max_retries: int = 3) -> str:
        """
        Generate text completion from prompt with automatic retries for transient 503/429 errors.
        """
        if self._is_dummy_key(self.api_key) or self._client_type == "mock":
            logger.info("API Key missing or dummy placeholder detected, using mock mode.")
            return self._mock_response(prompt)

        import time

        for attempt in range(1, max_retries + 1):
            try:
                if self._client_type == "google-genai":
                    from google.genai import types
                    config = types.GenerateContentConfig(
                        system_instruction=system_instruction
                    ) if system_instruction else None
                    
                    response = self._gemini_client.models.generate_content(
                        model=self.model,
                        contents=prompt,
                        config=config
                    )
                    return response.text or ""

                elif self._client_type == "google-generativeai":
                    full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
                    response = self._gemini_model.generate_content(full_prompt)
                    return response.text or ""

                elif self._client_type == "openai":
                    messages = []
                    if system_instruction:
                        messages.append({"role": "system", "content": system_instruction})
                    messages.append({"role": "user", "content": prompt})
                    
                    response = self._openai_client.chat.completions.create(
                        model=self.model,
                        messages=messages,
                        temperature=0.3
                    )
                    return response.choices[0].message.content or ""

                else:
                    return self._mock_response(prompt)

            except Exception as e:
                err_msg = str(e)
                if "API_KEY_INVALID" in err_msg or ("400" in err_msg and "INVALID_ARGUMENT" in err_msg):
                    print("\n[CẢNH BÁO] API Key không hợp lệ hoặc hết hạn. Vui lòng kiểm tra lại GEMINI_API_KEY trong file .env.")
                    print("Tự động chuyển sang chế độ Mô phỏng (Mock Mode) để tiếp tục...\n")
                    return self._mock_response(prompt)

                # Check for transient errors (503 high demand, temporary server errors)
                if ("503" in err_msg or "UNAVAILABLE" in err_msg):
                    if attempt < max_retries:
                        wait_time = attempt * 3
                        logger.warning(f"Server busy (503). Retrying in {wait_time}s (Attempt {attempt}/{max_retries})...")
                        print(f"\n[THÔNG BÁO] Máy chủ AI quá tải tạm thời (503). Đang thử lại sau {wait_time} giây (Thử lần {attempt}/{max_retries})...")
                        time.sleep(wait_time)
                        continue
                    else:
                        print("\n[CẢNH BÁO] Máy chủ Gemini API hiện tại quá tải (503). Tự động chuyển sang chế độ Mô phỏng (Mock Mode) để tiếp tục...")
                        return self._mock_response(prompt)
                
                # If daily quota limit is exhausted (429 RESOURCE_EXHAUSTED)
                if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg or "Quota exceeded" in err_msg:
                    print("\n[CẢNH BÁO] Hạn ngạch miễn phí (Free Tier Quota) của API Key hiện tại đã đạt giới hạn.")
                    print("Tự động chuyển sang chế độ Mô phỏng (Mock Mode) để tạo báo cáo hoàn tất...\n")
                    return self._mock_response(prompt)

                logger.error(f"Error generating LLM completion: {e}")
                raise RuntimeError(f"LLM generation failed: {str(e)}")

    def _mock_response(self, prompt: str) -> str:
        """Dynamic response generator that extracts topic and search observations from prompt."""
        logger.warning("Using dynamic fallback LLM response.")
        
        # Extract topic from prompt if present
        topic = "Nghiên cứu"
        topic_match = re.search(r'Chủ đề nghiên cứu của người dùng:\s*(.*?)(?=\n|$)', prompt)
        if topic_match:
            topic = topic_match.group(1).strip()

        # Generate a safe filename from topic
        clean_filename = re.sub(r'[^a-zA-Z0-9_\u00C0-\u024F\u1E00-\u1EFF]', '_', topic)
        clean_filename = re.sub(r'_+', '_', clean_filename).strip('_')[:40].lower()
        if not clean_filename:
            clean_filename = "bao_cao_nghien_cuu"
        filename = f"{clean_filename}.md"

        # If Observation is already present in prompt, parse search results and build structured report
        if "Observation:" in prompt:
            obs_match = re.search(r'Observation:\s*(.*)', prompt, re.DOTALL)
            obs_text = obs_match.group(1) if obs_match else ""
            
            titles = re.findall(r'"title":\s*"(.*?)"', obs_text)
            urls = re.findall(r'"url":\s*"(.*?)"', obs_text)
            snippets = re.findall(r'"snippet":\s*"(.*?)"', obs_text)
            
            ref_list = []
            for i in range(min(len(titles), len(urls))):
                t_clean = titles[i].replace('"', '')
                u_clean = urls[i]
                ref_list.append(f"- [{t_clean}]({u_clean})")
            if not ref_list:
                ref_list = ["- [Nguồn thông tin tổng hợp](https://google.com)"]
            ref_str = "\\n".join(ref_list)

            s0 = snippets[0].replace('"', '') if len(snippets) > 0 else 'Thị trường có bước phát triển mạnh mẽ.'
            s1 = snippets[1].replace('"', '') if len(snippets) > 1 else 'Đẩy mạnh đổi mới sáng tạo và công nghệ.'
            s2 = snippets[2].replace('"', '') if len(snippets) > 2 else 'Cơ hội mở rộng quy mô sản xuất và đầu tư.'

            summary_str = f"- **Thực trạng phát triển:** {s0}\\n- **Xu hướng dẫn đầu:** {s1}\\n- **Đánh giá triển vọng:** {s2}"

            report_content = f"# Báo Cáo Nghiên Cứu Chuyên Sâu: {topic}\\n\\n## 1. Tóm tắt điều hành (Executive Summary)\\n{summary_str}\\n\\n## 2. Bối cảnh & Thực trạng\\nTheo các dữ liệu tổng hợp gần nhất về **{topic}**, thị trường đang bước vào giai đoạn chuyển đổi chiến lược. Các đơn vị dẫn đầu đang tập trung mở rộng quy mô, nâng cao trải nghiệm người dùng và hoàn thiện cơ sở hạ tầng.\\n\\n## 3. Phân tích chi tiết & Dữ liệu cốt lõi\\n\\n### 3.1. Các thương hiệu & Xu hướng nổi bật\\n- **Thị phần & Nhãn hiệu:** Các thương hiệu lớn tiếp tục giữ vai trò dẫn dắt thị trường nhờ hạ tầng đồng bộ và chính sách giá cạnh tranh.\\n- **Chính sách hỗ trợ:** Các quy định và khung chính sách đang tạo điều kiện thúc đẩy phát triển bền vững.\\n\\n### 3.2. Bảng tổng hợp dữ liệu\\n| Hạng mục phân tích | Chi tiết & Đánh giá | Trạng thái |\\n| :--- | :--- | :--- |\\n| Thương hiệu dẫn đầu | Các nhãn hiệu uy tín hàng đầu | Đang mở rộng |\\n| Hạ tầng & Kỹ thuật | Tiếp tục nâng cấp và đầu tư mới | Đang triển khai |\\n| Chính sách & Hỗ trợ | Thúc đẩy chính sách ưu đãi | Hoàn thiện |\\n\\n## 4. Đánh giá & Xu hướng tương lai\\n\\n### 4.1. Thách thức & Cơ hội\\n- **Thách thức:** Chi phí đầu tư hạ tầng ban đầu và rào cản về thói quen người dùng.\\n- **Cơ hội:** Dịch chuyển xu hướng tiêu dùng xanh và sự đồng hành của cơ quan quản lý.\\n\\n## 5. Nguồn tài liệu tham khảo (References)\\n{ref_str}\\n"

            return f'''Thought: Tôi đã thu thập dữ liệu từ các quan sát cho đề tài "{topic}". Bây giờ tôi tiến hành viết báo cáo tổng hợp chi tiết theo đúng cấu trúc.
Action: save_report_to_file(filename="{filename}", content="{report_content}")'''

        # First step: search query based on user's topic
        search_query = topic.replace('"', '').replace("'", '')
        return f'''Thought: Tôi cần tìm kiếm thông tin về chủ đề: {search_query}
Action: web_search(query="{search_query}")'''
