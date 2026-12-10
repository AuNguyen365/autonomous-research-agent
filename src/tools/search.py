import logging
import urllib.parse
from typing import List, Dict
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger("ResearchAgent.Search")

def _search_ddg_api(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    try:
        try:
            from ddgs import DDGS
        except ImportError:
            from duckduckgo_search import DDGS
            
        results = []
        with DDGS() as ddgs:
            ddg_gen = ddgs.text(query, max_results=max_results)
            if ddg_gen:
                for r in ddg_gen:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", r.get("link", "")),
                        "snippet": r.get("body", r.get("snippet", ""))
                    })
        return results
    except Exception as e:
        logger.warning(f"DuckDuckGo API search failed: {e}. Falling back to HTML search.")
        return []

def _search_html_fallback(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Fallback search scraper using DuckDuckGo HTML or Bing HTML."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    encoded_query = urllib.parse.quote_plus(query)
    
    # Try DuckDuckGo Lite HTML
    url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
    results = []
    try:
        with httpx.Client(timeout=10.0, follow_redirects=True, headers=headers) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                links = soup.find_all("a", class_="result__a")
                snippets = soup.find_all("a", class_="result__snippet")
                
                for i, link in enumerate(links[:max_results]):
                    title = link.get_text(strip=True)
                    href = link.get("href", "")
                    
                    # Extract target URL if redirect URL
                    if href.startswith("//duckduckgo.com/l/?uddg="):
                        parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                        if "uddg" in parsed:
                            href = parsed["uddg"][0]
                            
                    snippet = snippets[i].get_text(strip=True) if i < len(snippets) else ""
                    if href and title:
                        results.append({"title": title, "url": href, "snippet": snippet})
    except Exception as e:
        logger.warning(f"HTML fallback search failed: {e}")
        
    return results

def web_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Tìm kiếm các bài viết, tin tức, tài liệu liên quan trên Internet.
    Trả về danh sách tiêu đề, URL và đoạn trích ngắn.
    
    Args:
        query: Từ khóa tìm kiếm
        max_results: Số lượng kết quả tối đa
        
    Returns:
        List[Dict[str, str]]: Danh sách kết quả [{'title': ..., 'url': ..., 'snippet': ...}]
    """
    logger.info(f"Executing web_search for query: '{query}'")
    
    # Try DDG API first
    results = _search_ddg_api(query, max_results=max_results)
    
    # Fallback if empty or failed
    if not results:
        results = _search_html_fallback(query, max_results=max_results)
        
    return results
