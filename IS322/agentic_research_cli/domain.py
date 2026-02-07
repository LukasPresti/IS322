from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

@dataclass
class Resource:
    """
    Represents a single piece of information or a source found during research.
    """
    url: str
    title: str
    summary: str
    content: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)

    def __str__(self):
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {self.title} ({self.url})"

@dataclass
class ResearchTopic:
    """
    Represents a broader topic being researched.
    """
    query: str
    resources: List[Resource] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def add_resource(self, resource: Resource):
        self.resources.append(resource)

@dataclass
class FeedbackResult:
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
