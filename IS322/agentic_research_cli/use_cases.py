from typing import List, Dict
from domain import ResearchTopic, Resource
from domain import ResearchTopic, Resource
from ports import SearchProvider, KnowledgeRepository, FeedbackProvider, ScreenshotProvider
from datetime import datetime

class ConductResearchUseCase:
    """
    Orchestrates the flow of researching a topic and saving the results.
    """
    def __init__(self, search_provider: SearchProvider, repo: KnowledgeRepository):
        self.search_provider = search_provider
        self.repo = repo

    def execute(self, query: str) -> ResearchTopic:
        # 1. Search for information
        print(f"Researching: {query}...")
        resources = self.search_provider.search(query)
        
        # 2. Create Topic entity
        topic = ResearchTopic(query=query)
        for res in resources:
            topic.add_resource(res)
            
        # 3. Save to repository (JSON)
        self.repo.save_topic(topic)

        # 4. Save as Markdown Report
        try:
            report_filename = query.replace(" ", "_").lower() + ".md"
            report_path = f"knowledge/{report_filename}"
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(f"# Research Report: {query}\n\n")
                f.write(f"**Date:** {topic.created_at.strftime('%Y-%m-%d %H:%M')}\n\n")
                
                for res in topic.resources:
                    f.write(f"## {res.title}\n")
                    f.write(f"**Source:** {res.url}\n\n")
                    f.write(f"{res.content if res.content else res.summary}\n\n")
                    f.write("---\n\n")
            print(f"Report saved to {report_path}")
        except Exception as e:
            print(f"Error saving markdown report: {e}")
        
        return topic

class ListKnowledgeUseCase:
    def __init__(self, repo: KnowledgeRepository):
        self.repo = repo
        
    def execute(self) -> List[str]:
        return self.repo.list_topics()

class GetFeedbackUseCase:
    def __init__(self, feedback_provider: FeedbackProvider):
        self.feedback_provider = feedback_provider

    def execute(self, content: str, mime_type: str = "text/plain", prompt: str = None) -> str:
        return self.feedback_provider.get_feedback(content, mime_type, prompt)

class CaptureScreenshotUseCase:
    def __init__(self, screenshot_provider: ScreenshotProvider):
        self.screenshot_provider = screenshot_provider

    def execute(self, url: str, output_path: str = None, selector: str = None, mobile: bool = False, full_page: bool = True) -> str:
        if not url.startswith("http"):
            url = "https://" + url
            
        if not output_path:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            device = "mobile" if mobile else "desktop"
            output_path = f"{domain}_{device}_{timestamp}.png"

        return self.screenshot_provider.capture(url, output_path, selector, mobile, full_page)

class GetHelpUseCase:
    """
    Provides structured help for AI Agents on how to use this toolkit.
    """
    def execute(self) -> Dict[str, str]:
        return {
            "overview": "Agentic Research CLI Toolkit. Use this to gather and store information.",
            "commands": {
                "py main.py research <query>": "Performs a web search, summarizes results, and saves them to the knowledge base.",
                "py main.py list": "Lists all previously researched topics stored in the knowledge base.",
                "py main.py feedback <file>": "Get AI feedback on a file.",
                "py main.py agent-help": "Displays this help message."
            },
            "best_practices": "When researching, use specific queries. Check 'list' first to avoid redundant research."
        }
