from pathlib import Path
import sys
import shutil
print("\033[H\033[2J", end="")
arguments = sys.argv[1:]
try:
    arguments[0]
except IndexError:
    print("No arguments provided.")
    print("Usage: python main.py --organize [source_directory]")
    sys.exit(1)



print(f"Arguments: {arguments}")
if arguments[0] == "-organize":
    src = Path(arguments[1]).expanduser().resolve() if len(arguments) > 1 else Path.cwd()

    file = 0
    for source in src.iterdir():
        suffix: str = source.suffix.lower()
        if not source.is_file() or source.name.startswith(".") or suffix == "":
            continue
        file += 1
        if suffix in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"}:
            dest: Path = src / "Images"
        elif suffix in {".mp4", ".mkv", ".avi", ".mov", ".wmv"}:
            dest = src / "Videos"
        elif suffix in {".mp3", ".wav", ".flac", ".aac"}:
            dest = src / "Audio"
        elif suffix in {".pdf", ".docx", ".txt", ".xlsx"}:
            dest = src / "Documents"
        elif suffix in {".zip", ".tar", ".gz", ".rar"}:
            dest = src / "Archives"
        elif suffix in {".py", ".js", ".html", ".css", ".java", ".c", ".cpp"}:
            dest = src / "Code"
        elif suffix in {".exe", ".msi", ".deb", ".rpm"}:
            dest = src / "Executables"
        elif suffix in {".sh", ".bat", ".cmd"}:
            dest = src / "Scripts"
        
        else:
            dest = src / "Others"
        destFolder: Path = dest
        destFolder.mkdir(exist_ok=True)
        shutil.move(str(source), str(destFolder/source.name))
        print(f"Moved: {source.name} -> {destFolder.name} ({file} files processed)")
