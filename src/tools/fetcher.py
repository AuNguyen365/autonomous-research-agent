import logging
import re
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger("ResearchAgent.Fetcher")

def fetch_web_content(url: str, max_chars: int = 4000) -> str:
    """
    Cào và đọc nội dung văn bản đầy đủ của một liên kết cụ thể khi cần đi sâu vào chi tiết.
    
    Args:
        url: Đường dẫn URL bài viết
        max_chars: Giới hạn số ký tự trả về để tránh quá tải ngữ cảnh
        
    Returns:
        str: Nội dung văn bản sạch trích xuất từ trang web, hoặc thông báo lỗi nếu thất bại.
    """
    logger.info(f"Executing fetch_web_content for URL: '{url}'")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5,vi;q=0.3",
    }
    
    try:
        with httpx.Client(timeout=12.0, follow_redirects=True, headers=headers) as client:
            response = client.get(url)
            if response.status_code != 200:
                return f"[LỖI FETCH]: HTTP status code {response.status_code} khi truy cập {url}"
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove scripts, styles, header, footer, nav
            for element in soup(["script", "style", "nav", "footer", "header", "noscript", "aside", "form"]):
                element.decompose()
                
            # Extract main article content if available, else body
            main_content = soup.find("article") or soup.find("main") or soup.find("div", id=re.compile(r'content|main', re.I)) or soup.body
            
            if not main_content:
                text = soup.get_text(separator="\n")
            else:
                text = main_content.get_text(separator="\n")
                
            # Clean up extra whitespace and empty lines
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = "\n".join(chunk for chunk in chunks if chunk)
            
            if len(clean_text) > max_chars:
                clean_text = clean_text[:max_chars] + f"\n\n[... Đã cắt bớt nội dung vì vượt quá {max_chars} ký tự ...]"
                
            if not clean_text:
                return f"[CẢNH BÁO]: Trang web {url} không chứa văn bản đọc được."
                
            return clean_text

    except httpx.TimeoutException:
        return f"[LỖI FETCH]: Quá thời gian chờ (Timeout) khi kết nối tới {url}"
    except Exception as e:
        logger.error(f"Error fetching {url}: {e}")
        return f"[LỖI FETCH]: Không thể đọc nội dung từ {url}. Chi tiết lỗi: {str(e)}"
