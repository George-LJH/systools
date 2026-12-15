from platform import uname_result
from pathlib import Path
import sys
import shutil
arguments = sys.argv[1:]

try:
    arguments[0]
except IndexError:
    print("No arguments provided.")
    print("Usage: python main.py --organize [source_directory]")
    sys.exit(1)



if arguments[0] == "--organize":
    src: Path = (
    Path(arguments[1]).expanduser().resolve()
    if len(arguments) > 1 and arguments[1] != "--skip-confirmation"
    else Path.cwd()
    )  
    try:
        skipConfirmation: bool = (arguments[1] == "--skip-confirmation"
        or arguments[2] == "--skip-confirmation")
    except IndexError:
        skipConfirmation = False
    if not skipConfirmation:
        print(f"ATTENTION: THIS SCRIPT WILL ORGANIZE FILES IN {src}\nProvide a path as a second argument to use on a different directory.")
        print("CONTINUE? (y/n): ", end="")
        confirmation = input().strip().lower()
        if confirmation != "y":
            print("Operation cancelled.")
            sys.exit(0)

    files = 0
    for source in src.iterdir():
        suffix: str = source.suffix.lower()
        if not source.is_file() or source.name.startswith(".") or suffix == "":
            continue
        files += 1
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
        print(f"Moved: {source.name} -> {destFolder.name} ({files} files processed)")
elif arguments[0] == "--info":
    import platform
    import os
    uname: uname_result = platform.uname()
    print(f"OS: {uname.system} {uname.release} ({uname.version})")
    print(f"Hostname: {uname.node}")
    print(f"Machine: {uname.machine}")
    print(f"Processor: {uname.processor}")
    print(f"Architecture: {platform.architecture()[0]}")
    print(f"CPU Cores: {os.cpu_count()}")
    print(f"Python Version: {platform.python_version()}")
    print(f"Python Implementation: {platform.python_implementation()}")
    import shutil
    total, used, free = shutil.disk_usage("/")
    print(f"Disk Usage: Total: {total // (2**30)} GiB, Used: {used // (2**30)} GiB, Free: {free // (2**30)} GiB")
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith(("MemTotal", "MemAvailable")):
                print(line.strip())
elif arguments[0] == "--help":
    print("Usage: python main.py [option] [source_directory]")
    print("Options:")
    print("  --organize [source_directory] [--skip-confirmation]\n    * Organizes files in the specified directory into categorized folders\n    * If not specified, the current directory is used.\n    * If --skip-confirmation is provided, the script will not ask for confirmation before organizing.")
    print("  --info: Displays system information.")
    print("  --help: Displays this help message.")
