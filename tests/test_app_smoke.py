from pathlib import Path
import py_compile


def test_streamlit_files_compile():
    root = Path(__file__).resolve().parents[1]
    files = [root / "app.py", *sorted((root / "pages").glob("*.py")), *sorted((root / "src").glob("*.py"))]
    for path in files:
        py_compile.compile(str(path), doraise=True)
