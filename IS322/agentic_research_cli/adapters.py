import json
import os
from typing import List
from datetime import datetime
from domain import ResearchTopic, Resource
from ports import SearchProvider, KnowledgeRepository, FeedbackProvider, ScreenshotProvider

class FileSystemRepository(KnowledgeRepository):
    def __init__(self, storage_dir: str = "knowledge"):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def _sanitize_filename(self, query: str) -> str:
        return "".join([c for c in query if c.isalpha() or c.isdigit() or c==' ']).rstrip().replace(" ", "_") + ".json"

    def save_topic(self, topic: ResearchTopic):
        filename = self._sanitize_filename(topic.query)
        path = os.path.join(self.storage_dir, filename)
        
        data = {
            "query": topic.query,
            "created_at": topic.created_at.isoformat(),
            "resources": [
                {
                    "url": r.url,
                    "title": r.title,
                    "summary": r.summary,
                    "content": r.content,
                    "timestamp": r.timestamp.isoformat()
                } for r in topic.resources
            ]
        }
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=4)

    def get_topic(self, query: str) -> ResearchTopic:
        # Simplistic retrieval for demo
        filename = self._sanitize_filename(query)
        path = os.path.join(self.storage_dir, filename)
        if not os.path.exists(path):
            return None
        
        with open(path, 'r') as f:
            data = json.load(f)
            
        topic = ResearchTopic(query=data['query'], created_at=datetime.fromisoformat(data['created_at']))
        for r_data in data['resources']:
            topic.add_resource(Resource(
                url=r_data['url'],
                title=r_data['title'],
                summary=r_data['summary'],
                content=r_data.get('content'),
                timestamp=datetime.fromisoformat(r_data['timestamp'])
            ))
        return topic

    def list_topics(self) -> List[str]:
        if not os.path.exists(self.storage_dir):
            return []
        return [f.replace(".json", "").replace("_", " ") for f in os.listdir(self.storage_dir) if f.endswith(".json")]

class MockSearchProvider(SearchProvider):
    """
    Simulates a search provider. In a real scenario, this would wrap
    Exa, Google Custom Search, or OpenAI's browsing tool.
    """
    def search(self, query: str) -> List[Resource]:
        # Implementation of a "real" search would go here.
        # For this framework, we return simulated results to prove the architecture works.
        return [
            Resource(
                url=f"https://example.com/search?q={query.replace(' ', '+')}",
                title=f"Result for {query}",
                summary=f"This is a simulated search result for '{query}'. It contains relevant information."
            ),
            Resource(
                url="https://docs.python.org/3/",
                title="Python Documentation",
                summary="Official Python documentation, always a good resource."
            )
        ]

# To make this truly "agentic" using OpenAI later, we would swap MockSearchProvider 
# with OpenAISearchProvider that calls the actual API.

class GeminiSearchProvider(SearchProvider):
    def __init__(self):
        self.client = None
        try:
            from google import genai
            from google.genai import types
            api_key = os.getenv("GEMINI_API_KEY")
            
            # Fallback: Try reading from ../API keys/.env
            if not api_key:
                try:
                    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "API keys", ".env")
                    if os.path.exists(env_path):
                        with open(env_path, "r") as f:
                            for line in f:
                                if line.startswith("GEMINI_API_KEY="):
                                    api_key = line.strip().split("=", 1)[1]
                                    break
                except Exception:
                    pass

            if api_key:
                self.client = genai.Client(api_key=api_key)
            else:
                print("Warning: GEMINI_API_KEY not found in environment or .env file.")
        except ImportError:
            print("Warning: google-genai library not installed.")

    def search(self, query: str) -> List[Resource]:
        if not self.client:
            return MockSearchProvider().search(query)
        
        try:
            from google.genai import types
            # Use Google Search grounding if available
            sys_instruct = "You are an expert researcher. detailed research on the user's query. Provide a comprehensive summary."
            
            # Note: The actual grounding tool usage depends on SDK version and account access.
            # We will attempt to use the 'google_search_retrieval' tool if possible, 
            # otherwise we rely on the model's internal knowledge and prompt it to act as a researcher.
            
            response = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[query],
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                    response_mime_type="text/plain"
                )
            )

            # Create a single comprehensive resource from the response
            # In a more advanced version, we would parse grounding metadata to get individual sources.
            
            summary_content = response.text
            
            # Try to extract sources from grounding metadata if available (this is SDK specific and might vary)
            # For now, we'll append a note about the source.
            
            return [
                Resource(
                    url="gemini-search-result",
                    title=f"Comprehensive Research on {query}",
                    summary="AI-generated research report based on Google Search results.",
                    content=summary_content
                )
            ]
            
        except Exception as e:
            print(f"Error during Gemini search: {e}. Falling back to Mock.")
            return MockSearchProvider().search(query)

class GeminiFeedbackProvider(FeedbackProvider):
    def __init__(self):
        self.client = None
        try:
            from google import genai
            api_key = os.getenv("GEMINI_API_KEY")
            
            # Fallback: Try reading from ../API keys/.env
            if not api_key:
                try:
                    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "API keys", ".env")
                    if os.path.exists(env_path):
                        with open(env_path, "r") as f:
                            for line in f:
                                if line.startswith("GEMINI_API_KEY="):
                                    api_key = line.strip().split("=", 1)[1]
                                    break
                except Exception:
                    pass

            if api_key:
                self.client = genai.Client(api_key=api_key)
            else:
                print("Warning: GEMINI_API_KEY not found in environment or .env file.")
        except ImportError:
            print("Warning: google-genai library not installed.")

    def get_feedback(self, content: str, mime_type: str, prompt: str = None) -> str:
        if not self.client:
            return "Error: Gemini client not initialized. Check API key and library installation."
        
        default_prompt = "Please review this content and provide constructive feedback."
        user_prompt = prompt if prompt else default_prompt
        
    def get_feedback(self, content: str, mime_type: str, prompt: str = None) -> str:
        if not self.client:
            return "Error: Gemini client not initialized. Check API key and library installation."
        
        default_prompt = "Please review this content and provide constructive feedback."
        user_prompt = prompt if prompt else default_prompt
        
        try:
            from google.genai import types
            
            contents = [user_prompt]
            
            if mime_type.startswith("image"):
                # For images, 'content' is expected to be the file path
                # We need to read the file relative to the current working directory or absolute path
                image_path = content
                if os.path.exists(image_path):
                    with open(image_path, "rb") as f:
                        image_bytes = f.read()
                    
                    # Construct the image part for Gemini
                    # Depending on the specific SDK version, this might vary.
                    # Standard pattern for google-genai / types
                    
                    # Mapping generic mime types to specific ones if needed, 
                    # but usually image/png or image/jpeg is fine.
                    
                    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
                    contents.append(image_part)
                else:
                    return f"Error: Image file not found at {image_path}"
            else:
                 # Text content
                 contents.append(content)

            response = self.client.models.generate_content(
                model="gemini-2.0-flash", 
                contents=contents
            )
            return response.text
        except Exception as e:
            return f"Error calling Gemini API: {str(e)}"

class MockFeedbackProvider(FeedbackProvider):
    def get_feedback(self, content: str, mime_type: str, prompt: str = None) -> str:
        return f"Mock Feedback for content ({mime_type}): Looks good! (Prompt: {prompt})"

class PlaywrightScreenshotProvider(ScreenshotProvider):
    def capture(self, url: str, output_path: str, selector: str = None, mobile: bool = False, full_page: bool = True) -> str:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return "Error: playwright library not installed. Run 'pip install playwright' and 'playwright install'."

        with sync_playwright() as p:
            # Browser selection
            browser = p.chromium.launch()
            
            # Context options for device emulation
            context_options = {}
            if mobile:
                # Emulate Pixel 5
                pixel_5 = p.devices['Pixel 5']
                context_options.update(pixel_5)
            else:
                # Standard Desktop 1920x1080
                context_options.update({"viewport": {"width": 1920, "height": 1080}})
            
            context = browser.new_context(**context_options)
            page = context.new_page()
            
            print(f"Navigating to {url}...")
            page.goto(url)
            
            # Evaluate selector vs full page
            try:
                if selector:
                    element = page.locator(selector).first
                    if element.is_visible():
                        element.screenshot(path=output_path)
                    else:
                        print(f"Warning: Selector '{selector}' not found or visible. Capturing full page instead.")
                        page.screenshot(path=output_path, full_page=full_page)
                else:
                    page.screenshot(path=output_path, full_page=full_page)
                    
                path = os.path.abspath(output_path)
                return f"Screenshot saved to {path}"
            except Exception as e:
                return f"Error capturing screenshot: {str(e)}"
            finally:
                browser.close()

class MockScreenshotProvider(ScreenshotProvider):
    def capture(self, url: str, output_path: str, selector: str = None, mobile: bool = False, full_page: bool = True) -> str:
        # Simulate creating a file
        with open(output_path, 'w') as f:
            f.write("Mock Screenshot Content")
        return f"Mock Screenshot saved to {output_path} (URL: {url}, Mobile: {mobile})"
