import re
import ast
import json
import logging
from typing import Callable, Optional, Dict, Any, List
from src.config import Config
from src.tools import web_search, fetch_web_content, save_report_to_file
from src.llm import LLMClient
from src.agent.prompt import SYSTEM_PROMPT

logger = logging.getLogger("ResearchAgent.Engine")

class ReActStep:
    def __init__(self, step_num: int, thought: str, action_raw: str, tool_name: str, tool_args: Dict[str, Any], observation: str):
        self.step_num = step_num
        self.thought = thought
        self.action_raw = action_raw
        self.tool_name = tool_name
        self.tool_args = tool_args
        self.observation = observation

class ReActEngine:
    def __init__(self, llm_client: Optional[LLMClient] = None, max_iterations: Optional[int] = None):
        self.llm = llm_client or LLMClient()
        self.max_iterations = max_iterations or Config.MAX_ITERATIONS
        self.steps: List[ReActStep] = []
        
    def _parse_action(self, text: str) -> tuple[str, Dict[str, Any]]:
        """
        Parses tool action from LLM response.
        Example action strings:
          web_search(query="xu hướng AI 2026")
          fetch_web_content(url="https://example.com")
          save_report_to_file(filename="report.md", content="# Report...")
        """
        match = re.search(r'Action:\s*([a-zA-Z0-9_]+)\s*\((.*)\)', text, re.DOTALL)
        if not match:
            # Try matching without "Action:" prefix if present in tool call
            match = re.search(r'([a-zA-Z0-9_]+)\s*\((.*)\)', text, re.DOTALL)
            if not match:
                raise ValueError("Could not parse Action format from response.")
                
        tool_name = match.group(1).strip()
        raw_args = match.group(2).strip()
        
        args = {}
        # Try AST evaluation for literal keyword arguments
        try:
            # Wrap in a dummy function call to evaluate safely with ast
            node = ast.parse(f"func({raw_args})").body[0].value
            for kw in node.keywords:
                args[kw.arg] = ast.literal_eval(kw.value)
        except Exception:
            # Fallback regex extraction for arguments
            if tool_name == "web_search":
                q_match = re.search(r'query\s*=\s*["\'](.*?)["\']', raw_args, re.DOTALL)
                if q_match:
                    args["query"] = q_match.group(1)
            elif tool_name == "fetch_web_content":
                u_match = re.search(r'url\s*=\s*["\'](.*?)["\']', raw_args, re.DOTALL)
                if u_match:
                    args["url"] = u_match.group(1)
            elif tool_name == "save_report_to_file":
                f_match = re.search(r'filename\s*=\s*["\'](.*?)["\']', raw_args, re.DOTALL)
                c_match = re.search(r'content\s*=\s*["\'](.*?)["\']', raw_args, re.DOTALL)
                if f_match:
                    args["filename"] = f_match.group(1)
                if c_match:
                    args["content"] = c_match.group(1)
                    
        return tool_name, args

    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> tuple[str, bool]:
        """
        Executes registered tools and returns (observation_string, is_final_report).
        """
        if tool_name == "web_search":
            query = args.get("query", "")
            if not query:
                return "Lỗi: Tham số 'query' không được để trống trong web_search.", False
            results = web_search(query=query)
            obs = f"Kết quả tìm kiếm cho từ khóa '{query}':\n" + json.dumps(results, ensure_ascii=False, indent=2)
            return obs, False

        elif tool_name == "fetch_web_content":
            url = args.get("url", "")
            if not url:
                return "Lỗi: Tham số 'url' không được để trống trong fetch_web_content.", False
            content = fetch_web_content(url=url)
            obs = f"Nội dung thu thập được từ {url}:\n---\n{content}\n---"
            return obs, False

        elif tool_name == "save_report_to_file":
            filename = args.get("filename", "report.md")
            content = args.get("content", "")
            if not content:
                return "Lỗi: Nội dung báo cáo 'content' không được để trống.", False
            success = save_report_to_file(filename=filename, content=content)
            if success:
                return f"Thành công: Báo cáo đã được lưu vào file '{filename}'.", True
            else:
                return f"Lỗi: Không thể lưu báo cáo vào file '{filename}'.", False

        else:
            return f"Lỗi: Không tìm thấy công cụ '{tool_name}'. Các công cụ hợp lệ: web_search, fetch_web_content, save_report_to_file.", False

    def run(self, research_topic: str, callback: Optional[Callable[[ReActStep], None]] = None) -> Dict[str, Any]:
        """
        Runs the ReAct research loop for a given topic.
        
        Args:
            research_topic: The topic or research question provided by the user.
            callback: Optional progress listener callback function receiving ReActStep objects.
            
        Returns:
            Dict[str, Any]: Summary of execution status, total steps, and output file path if created.
        """
        self.steps.clear()
        history = f"Chủ đề nghiên cứu của người dùng: {research_topic}\n\nHãy bắt đầu vòng lặp ReAct."
        
        report_saved = False
        final_filename = ""
        
        for iteration in range(1, self.max_iterations + 1):
            logger.info(f"--- ReAct Iteration {iteration}/{self.max_iterations} ---")
            
            # If we are at max_iterations - 1 and haven't saved report, hint LLM to wrap up
            prompt = history
            if iteration == self.max_iterations and not report_saved:
                prompt += "\n\n[HỆ THỐNG]: Bạn đã đạt đến giới hạn số lần tra cứu. Hãy tổng hợp toàn bộ dữ liệu hiện có và gọi công cụ `save_report_to_file` ngay bây giờ."
                
            response = self.llm.generate(prompt=prompt, system_instruction=SYSTEM_PROMPT)
            
            # Extract Thought and Action
            thought_match = re.search(r'Thought:\s*(.*?)(?=Action:|$)', response, re.DOTALL)
            thought = thought_match.group(1).strip() if thought_match else response.strip()
            
            try:
                tool_name, tool_args = self._parse_action(response)
                action_raw = f"{tool_name}({tool_args})"
            except Exception as e:
                # Self-Correction prompt if action parsing fails
                observation = f"Lỗi định dạng Action: {e}. Vui lòng phản hồi đúng cú pháp Thought:... Action: tool_name(param=...)."
                history += f"\n\n{response}\n\nObservation:\n{observation}"
                step = ReActStep(iteration, thought, "Invalid Action", "none", {}, observation)
                self.steps.append(step)
                if callback:
                    callback(step)
                continue
                
            # Execute tool
            observation, is_final = self._execute_tool(tool_name, tool_args)
            
            step = ReActStep(iteration, thought, action_raw, tool_name, tool_args, observation)
            self.steps.append(step)
            
            if callback:
                callback(step)
                
            if is_final:
                report_saved = True
                final_filename = tool_args.get("filename", "bao_cao_nghien_cuu.md")
                break
                
            # Append interaction to history
            history += f"\n\nThought: {thought}\nAction: {tool_name}({tool_args})\n\nObservation:\n{observation}"
            
        return {
            "success": report_saved,
            "total_steps": len(self.steps),
            "report_filename": final_filename,
            "steps": self.steps
        }
