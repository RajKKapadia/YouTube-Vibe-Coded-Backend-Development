from pathlib import Path
import sys

import uvicorn


def main() -> None:
    src_path = Path(__file__).resolve().parent / "src"
    sys.path.insert(0, str(src_path))
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
