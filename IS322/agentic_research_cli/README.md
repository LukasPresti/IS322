# Agentic Research CLI Toolkit

## Overview
This toolkit is a Command Line Interface (CLI) designed for AI Agents to autonomously research topics, store findings, and retrieve knowledge. It is built using "Uncle Bob" Martin's Clean Architecture principles to ensure modularity, testability, and maintainability.

## Architecture
The project follows a strict separation of concerns:
- **Domain**: Core business entities (`ResearchTopic`, `Resource`).
- **Use Cases**: Application logic (`ConductResearch`, `ListKnowledge`).
- **Adapters**: Implementations for File I/O and Search.
- **Main**: Entry point and dependency injection.

## Installation
1. Ensure Python 3.8+ is installed.
2. Navigate to the `agentic_research_cli` directory.
3. (Optional) Create a virtual environment: `python -m venv venv`.

## Usage for AI Agents

### 1. Self-Discovery (Help)
To understand available tools and commands, run:
```bash
python main.py agent-help
```
This will output a JSON object describing the capabilities of the toolkit.

### 2. Conducting Research
To research a topic (e.g., "Clean Architecture"):
```bash
python main.py research "Clean Architecture"
```
**Behavior**:
- Searches the web (currently simulated/mocked).
- Summarizes findings.
- Saves the data to a local `knowledge/` directory as a JSON file.
- internal structure: `knowledge/Clean_Architecture.json`.

### 3. Listing Knowledge
To see what has already been researched:
```bash
python main.py list
```

## Directory Structure
```
agentic_research_cli/
├── domain.py       # Core Entities
├── ports.py        # Abstract Interfaces
├── use_cases.py    # Business Logic
├── adapters.py     # Concrete Implementations (File Repo, mock Search)
└── main.py         # CLI Entry Point
```

## Extension Guide
- **Real Search**: Modify `adapters.py` to implement `SearchProvider` using OpenAI's wrapper or another API.
- **Database**: Create a new class in `adapters.py` implementing `KnowledgeRepository` (e.g., `SQLRepository`).
