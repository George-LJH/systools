from pathlib import Path

suffixes = (
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff",
    ".mp4", ".mkv", ".avi", ".mov", ".wmv",
    ".mp3", ".wav", ".flac", ".aac",
    ".pdf", ".docx", ".txt", ".xlsx",
    ".zip", ".tar", ".gz", ".rar",
    ".py", ".js", ".html", ".css", ".java", ".c", ".cpp",
    ".exe", ".msi", ".deb", ".rpm",
    ".sh", ".bat", ".cmd",
)

output_dir = Path(__file__).resolve().parent / "dummy"
output_dir.mkdir(exist_ok=True)

for suffix in suffixes:
    file_path = output_dir / f"sample{suffix}"
    if file_path.exists():
        print(f"Already exists: {file_path.name}")
    else:
        file_path.touch()
        print(f"Created: {file_path.name}")

print(f"Test files are in: {output_dir}")