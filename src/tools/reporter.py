import logging
import re
from pathlib import Path
from src.config import Config

logger = logging.getLogger("ResearchAgent.Reporter")

def save_report_to_file(filename: str, content: str) -> bool:
    """
    Lưu file báo cáo cuối cùng vào hệ thống (định dạng Markdown).
    
    Args:
        filename: Tên file (ví dụ: 'bao_cao_ai_2026.md' hoặc chỉ 'bao_cao_ai_2026')
        content: Nội dung báo cáo định dạng Markdown
        
    Returns:
        bool: True nếu lưu thành công, False nếu có lỗi
    """
    try:
        Config.ensure_directories()
        
        # Ensure .md extension
        if not filename.endswith(".md"):
            filename += ".md"
            
        # Sanitize filename
        safe_filename = re.sub(r'[\\/*?:"<>|]', "_", filename)
        
        filepath = Config.REPORTS_DIR / safe_filename
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
            
        logger.info(f"Successfully saved research report to: {filepath.absolute()}")
        try:
            print(f"\n[SUCCESS] Báo cáo đã được lưu thành công tại: {filepath.absolute()}")
        except UnicodeEncodeError:
            print(f"\n[SUCCESS] Report saved successfully to: {filepath.absolute()}")
        return True

    except Exception as e:
        logger.error(f"Failed to save report to file '{filename}': {e}")
        try:
            print(f"\n[ERROR] Không thể lưu file báo cáo: {e}")
        except UnicodeEncodeError:
            print(f"\n[ERROR] Failed to save report file: {e}")
        return False
