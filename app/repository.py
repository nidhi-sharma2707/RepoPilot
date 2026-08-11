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
        ".h": "C/C++ Header",
        ".hpp": "C++ Header",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".cs": "C#",
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sql": "SQL",
        ".sh": "Shell",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".json": "JSON",
        ".xml": "XML",
        ".md": "Markdown",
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
            reverse=True,
        )
    )


def analyze_code_quality(repo_path: Path, files: list[str]) -> dict:
    """Analyze lines of code, comments, TODOs and FIXMEs."""

    total_lines = 0
    code_lines = 0
    blank_lines = 0
    comment_lines = 0
    todo_count = 0
    fixme_count = 0

    text_extensions = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".cpp",
        ".c",
        ".h",
        ".hpp",
        ".go",
        ".rs",
        ".php",
        ".rb",
        ".cs",
        ".html",
        ".css",
        ".scss",
        ".sql",
        ".sh",
        ".yaml",
        ".yml",
        ".json",
        ".xml",
        ".md",
    }

    for relative_file in files:
        file_path = repo_path / relative_file

        if file_path.suffix.lower() not in text_extensions:
            continue

        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="ignore",
            )
        except (OSError, UnicodeError):
            continue

        lines = content.splitlines()

        total_lines += len(lines)

        for line in lines:
            stripped = line.strip()

            if not stripped:
                blank_lines += 1
                continue

            lower_line = stripped.lower()

            if "todo" in lower_line:
                todo_count += 1

            if "fixme" in lower_line:
                fixme_count += 1

            if (
                stripped.startswith("#")
                or stripped.startswith("//")
                or stripped.startswith("/*")
                or stripped.startswith("*")
            ):
                comment_lines += 1
            else:
                code_lines += 1

    return {
        "total_lines": total_lines,
        "code_lines": code_lines,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines,
        "todo_count": todo_count,
        "fixme_count": fixme_count,
    }


def detect_dependencies(repo_path: Path, files: list[str]) -> dict:
    """Detect common dependency/configuration files."""

    dependency_files = []

    dependency_patterns = {
        "Python": [
            "requirements.txt",
            "pyproject.toml",
            "Pipfile",
            "poetry.lock",
        ],
        "JavaScript/TypeScript": [
            "package.json",
            "package-lock.json",
            "yarn.lock",
            "pnpm-lock.yaml",
        ],
        "Java": [
            "pom.xml",
            "build.gradle",
            "build.gradle.kts",
        ],
        "Rust": [
            "Cargo.toml",
            "Cargo.lock",
        ],
        "Go": [
            "go.mod",
            "go.sum",
        ],
    }

    file_names = {Path(file).name for file in files}

    detected = {}

    for ecosystem, patterns in dependency_patterns.items():
        matches = [
            pattern
            for pattern in patterns
            if pattern in file_names
        ]

        if matches:
            detected[ecosystem] = matches
            dependency_files.extend(matches)

    return {
        "ecosystems": detected,
        "dependency_files": sorted(set(dependency_files)),
        "total_dependency_files": len(set(dependency_files)),
    }


def find_largest_files(
    repo_path: Path,
    files: list[str],
    limit: int = 10,
) -> list[dict]:
    """Find the largest files in the repository."""

    file_sizes = []

    for relative_file in files:
        file_path = repo_path / relative_file

        try:
            size = file_path.stat().st_size
        except OSError:
            continue

        file_sizes.append(
            {
                "file": relative_file,
                "size_bytes": size,
            }
        )

    file_sizes.sort(
        key=lambda item: item["size_bytes"],
        reverse=True,
    )

    return file_sizes[:limit]


def analyze_repository(repo_path: Path) -> dict:
    """Perform comprehensive repository analysis."""

    files = []
    directories = []

    ignored = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".next",
        "dist",
        "build",
    }

    for path in repo_path.rglob("*"):

        if any(part in ignored for part in path.parts):
            continue

        if path.is_dir():
            directories.append(
                str(path.relative_to(repo_path))
            )

        elif path.is_file():
            files.append(
                str(path.relative_to(repo_path))
            )

    languages = detect_languages(files)

    code_quality = analyze_code_quality(
        repo_path,
        files,
    )

    dependencies = detect_dependencies(
        repo_path,
        files,
    )

    largest_files = find_largest_files(
        repo_path,
        files,
    )

    return {
        "summary": {
            "total_files": len(files),
            "total_directories": len(directories),
            "total_lines": code_quality["total_lines"],
        },
        "languages": languages,
        "code_quality": code_quality,
        "dependencies": dependencies,
        "largest_files": largest_files,
        "files": files[:100],
        "directories": directories[:100],
    }