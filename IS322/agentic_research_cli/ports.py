from abc import ABC, abstractmethod
from typing import List
from domain import ResearchTopic, Resource

class SearchProvider(ABC):
    """
    Port (Interface) for any service that can perform searches.
    """
    @abstractmethod
    def search(self, query: str) -> List[Resource]:
        pass

class KnowledgeRepository(ABC):
    """
    Port (Interface) for persisting research data.
    """
    @abstractmethod
    def save_topic(self, topic: ResearchTopic):
        pass

    @abstractmethod
    def get_topic(self, query: str) -> ResearchTopic:
        pass
    
    @abstractmethod
    def list_topics(self) -> List[str]:
        pass

class FeedbackProvider(ABC):
    @abstractmethod
    def get_feedback(self, content: str, mime_type: str, prompt: str = None) -> str:
        """
        Analyze the content and return feedback.
        """
        pass

class ScreenshotProvider(ABC):
    @abstractmethod
    def capture(self, url: str, output_path: str, selector: str = None, mobile: bool = False, full_page: bool = True) -> str:
        """
        Capture a screenshot of the URL.
        """
        pass
