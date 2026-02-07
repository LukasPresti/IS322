import argparse
import sys
import json
from use_cases import ConductResearchUseCase, GetHelpUseCase, ListKnowledgeUseCase, GetFeedbackUseCase, CaptureScreenshotUseCase
from adapters import FileSystemRepository, MockSearchProvider, GeminiFeedbackProvider, MockFeedbackProvider, PlaywrightScreenshotProvider, MockScreenshotProvider

def main():
    parser = argparse.ArgumentParser(description="Agentic Research CLI Toolkit")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Research Command
    research_parser = subparsers.add_parser("research", help="Research a new topic")
    research_parser.add_argument("query", type=str, help="The topic to research")

    # List Command
    subparsers.add_parser("list", help="List stored topics")
    
    # Help Command
    subparsers.add_parser("agent-help", help="Show structured help for agents")

    # Feedback Command
    feedback_parser = subparsers.add_parser("feedback", help="Get feedback on a file")
    feedback_parser.add_argument("file", type=str, help="Path to the file to review")
    feedback_parser.add_argument("--prompt", type=str, help="Custom prompt for the feedback", default=None)
    feedback_parser.add_argument("--mock", action="store_true", help="Use mock provider")

    # Screenshot Command
    screenshot_parser = subparsers.add_parser("screenshot", help="Capture a website screenshot")
    screenshot_parser.add_argument("file", type=str, help="URL to capture")
    screenshot_parser.add_argument("--out", type=str, help="Output filename", default=None)
    screenshot_parser.add_argument("--selector", type=str, help="CSS selector to capture", default=None)
    screenshot_parser.add_argument("--mobile", action="store_true", help="Emulate mobile device (Pixel 5)")
    screenshot_parser.add_argument("--no-full-page", action="store_true", help="Capture viewport only instead of full page")
    screenshot_parser.add_argument("--mock", action="store_true", help="Use mock provider")

    args = parser.parse_args()

    # Dependency Injection
    repo = FileSystemRepository()
    # Check for API Key to decide on provider
    import os
    # Fallback env check
    try:
         env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "API keys", ".env")
         if os.path.exists(env_path):
             with open(env_path, "r") as f:
                for line in f:
                    if line.startswith("GEMINI_API_KEY="):
                        os.environ["GEMINI_API_KEY"] = line.strip().split("=", 1)[1]
    except:
        pass

    if os.getenv("GEMINI_API_KEY"):
         from adapters import GeminiSearchProvider
         searcher = GeminiSearchProvider()
    else:
         searcher = MockSearchProvider()
    
    if args.command == "research":
        use_case = ConductResearchUseCase(searcher, repo)
        topic = use_case.execute(args.query)
        print(f"Successfully researched '{topic.query}' and saved {len(topic.resources)} resources.")
        print(json.dumps([r.__dict__ for r in topic.resources], default=str, indent=2))
        
    elif args.command == "list":
        use_case = ListKnowledgeUseCase(repo)
        topics = use_case.execute()
        print("Knowledge Base Topics:")
        for t in topics:
            print(f"- {t}")
            
    elif args.command == "agent-help":
        use_case = GetHelpUseCase()
        print(json.dumps(use_case.execute(), indent=4))

    elif args.command == "feedback":
        if args.mock:
            feedback_provider = MockFeedbackProvider()
        else:
            feedback_provider = GeminiFeedbackProvider()
        
        use_case = GetFeedbackUseCase(feedback_provider)
        
        try:
            # Determine mime-type first
            mime_type = "text/plain"
            is_binary = False
            
            if args.file.endswith(".py"):
                mime_type = "text/x-python"
            elif args.file.endswith(".md"):
                mime_type = "text/markdown"
            elif args.file.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                mime_type = "image/png" # Simplify to png for generic image handling or detect specific
                if args.file.lower().endswith(".jpg") or args.file.lower().endswith(".jpeg"):
                    mime_type = "image/jpeg"
                elif args.file.lower().endswith(".webp"):
                    mime_type = "image/webp"
                is_binary = True

            # Read content
            if is_binary:
                # For binary files (images), we pass the PATH, not the content string
                # The adapter will handle reading the bytes
                content = args.file
            else:
                with open(args.file, 'r', encoding='utf-8') as f:
                    content = f.read()

            print(f"Getting feedback for '{args.file}' ({mime_type})...")
            result = use_case.execute(content=content, mime_type=mime_type, prompt=args.prompt)
            print("\n--- Feedback ---\n")
            print(result)
            print("\n----------------\n")
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found.")
        except Exception as e:
            print(f"Error: {e}")

    elif args.command == "screenshot":
        if args.mock:
            screenshot_provider = MockScreenshotProvider()
        else:
            screenshot_provider = PlaywrightScreenshotProvider()

        use_case = CaptureScreenshotUseCase(screenshot_provider)
        
        try:
            print(f"Capturing screenshot of {args.file}...")
            result = use_case.execute(
                url=args.file,  # args.file is the positional arg for URL/File
                output_path=args.out,
                selector=args.selector,
                mobile=args.mobile,
                full_page=not args.no_full_page
            )
            print(result)
        except Exception as e:
            print(f"Error: {e}")
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
