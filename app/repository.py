from pathlib import Path
from git import Repo
import uuid


CLONE_DIR = Path("temp")


def clone_repository(repo_url: str) -> Path:
    """Clone a GitHub repository into a temporary directory."""

    repo_id = str(uuid.uuid4())[:8]
    destination = CLONE_DIR / repo_id

    destination.parent.mkdir(parents=True, exist_ok=True)

    Repo.clone_from(repo_url, destination)

    return destination


def detect_languages(files: list[str]) -> dict:
    """Detect programming languages from repository files."""

    extension_map = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".cs": "C#",
        ".html": "HTML",
        ".css": "CSS",
        ".sql": "SQL",
    }

    language_counts = {}

    for file in files:
        extension = Path(file).suffix.lower()

        if extension in extension_map:
            language = extension_map[extension]

            language_counts[language] = (
                language_counts.get(language, 0) + 1
            )

    return dict(
        sorted(
            language_counts.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )


def analyze_repository(repo_path: Path) -> dict:
    """Analyze the basic structure of a cloned repository."""

    files = []
    directories = []

    ignored = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".next",
    }

    for path in repo_path.rglob("*"):

        if any(part in ignored for part in path.parts):
            continue

        if path.is_dir():
            directories.append(str(path.relative_to(repo_path)))

        elif path.is_file():
            files.append(str(path.relative_to(repo_path)))

    languages = detect_languages(files)

    return {
        "total_files": len(files),
        "total_directories": len(directories),
        "languages": languages,
        "files": files[:100],
        "directories": directories[:100],
    }