from pathlib import Path
import sys
try:
    arguments = sys.argv[1:]
except IndexError:
    print("No arguments provided.")
    sys.exit(1)
print(f"Arguments: {arguments}")
if arguments[0] == "--organize-folders":
    files = [f.name for f in Path.cwd().iterdir() if f.is_file()]
    print(files)

