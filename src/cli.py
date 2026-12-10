import argparse
import sys
import os
from pathlib import Path

# Ensure UTF-8 output encoding for Windows command line
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.status import Status
from rich import print as rprint

from src.config import Config
from src.llm import LLMClient
from src.agent import ReActEngine
from src.agent.react_engine import ReActStep

console = Console(highlight=False)

def render_banner():
    banner = """
   AUTONOMOUS RESEARCH AGENT
   ============================
   Chuyên viên Nghiên cứu & Phân tích Cấp cao
   Agentic ReAct Workflow (Search -> Scrape -> Aggregate -> Report)
    """
    console.print(Panel(banner, style="bold cyan", expand=False))

def step_callback(step: ReActStep):
    """Callback triggered on each ReAct step to render formatted output in CLI."""
    console.print(f"\n[bold yellow]--- [ Bước {step.step_num} ] ---[/bold yellow]")
    
    # Render Thought
    console.print(Panel(step.thought, title="[bold magenta]Thought (Suy nghĩ)[/bold magenta]", border_style="magenta"))
    
    # Render Action
    action_info = f"[bold green]Tool:[/bold green] {step.tool_name}\n[bold green]Args:[/bold green] {step.tool_args}"
    console.print(Panel(action_info, title="[bold green]Action (Hành động)[/bold green]", border_style="green"))
    
    # Render Observation (truncated if too long)
    obs_preview = step.observation
    if len(obs_preview) > 1000:
        obs_preview = obs_preview[:1000] + "\n... [Đã cắt bớt để hiển thị gọn]"
    console.print(Panel(obs_preview, title="[bold blue]Observation (Quan sát)[/bold blue]", border_style="blue"))

def main():
    parser = argparse.ArgumentParser(description="Autonomous Research Agent CLI")
    parser.add_argument("--topic", "-t", type=str, help="Chủ đề hoặc câu hỏi nghiên cứu")
    parser.add_argument("--provider", "-p", type=str, choices=["gemini", "openai"], default=Config.LLM_PROVIDER, help="LLM Provider (gemini hoặc openai)")
    parser.add_argument("--model", "-m", type=str, default=Config.LLM_MODEL, help="Tên mô hình LLM")
    parser.add_argument("--max-steps", type=int, default=Config.MAX_ITERATIONS, help="Số lần tra cứu tối đa")
    
    args = parser.parse_args()
    
    render_banner()
    
    topic = args.topic
    if not topic:
        console.print("[bold yellow]Nhập chủ đề hoặc câu hỏi nghiên cứu của bạn:[/bold yellow]")
        topic = input("> ").strip()
        
    if not topic:
        console.print("[bold red]Lỗi: Chủ đề nghiên cứu không được để trống![/bold red]")
        sys.exit(1)

    console.print(f"\n[bold cyan] Đang khởi tạo Research Agent ({args.provider.upper()} - {args.model})...[/bold cyan]")
    
    llm = LLMClient(provider=args.provider, model=args.model)
    engine = ReActEngine(llm_client=llm, max_iterations=args.max_steps)
    
    console.print(f"\n[bold yellow] Bắt đầu quá trình nghiên cứu:[/bold yellow] [italic]{topic}[/italic]\n")
    
    with Status("[bold cyan]Agent đang tự động lập kế hoạch và thu thập thông tin...[/bold cyan]", console=console):
        result = engine.run(research_topic=topic, callback=step_callback)

    console.print("\n" + "="*60)
    if result["success"]:
        report_file = result["report_filename"]
        filepath = Config.REPORTS_DIR / report_file
        console.print(f"\n[bold green] NGHIÊN CỨU HOÀN TẤT![/bold green] (Tổng số bước: {result['total_steps']})")
        console.print(f" Báo cáo đã lưu tại: [bold underline]{filepath.absolute()}[/bold underline]\n")
        
        if filepath.exists():
            console.print(Panel("[bold]Xem trước báo cáo Markdown:[/bold]", style="bold white"))
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            console.print(Markdown(content))
    else:
        console.print(f"\n[bold red] Quá trình nghiên cứu chưa hoàn thành xuất file báo cáo.[/bold red]")

if __name__ == "__main__":
    main()
