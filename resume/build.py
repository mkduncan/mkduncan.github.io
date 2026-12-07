"""Rebuild assets/resume.pdf from resume/resume.html using headless Edge or Chrome."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "resume" / "resume.html"
TARGET = ROOT / "assets" / "resume.pdf"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "msedge", "google-chrome", "chromium",
]

browser = next((b for b in BROWSERS if Path(b).exists() or shutil.which(b)), None)
if not browser:
    sys.exit("No Edge or Chrome found.")

with tempfile.TemporaryDirectory() as tmp:
    raw = Path(tmp) / "resume.pdf"
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         f"--user-data-dir={Path(tmp) / 'profile'}", f"--print-to-pdf={raw}", SOURCE.as_uri()],
        check=True, capture_output=True,
    )
    reader = PdfReader(raw)
    writer = PdfWriter(clone_from=reader)  # keeps the accessibility tags and document language
    writer.add_metadata({
        "/Title": "Michael Kirkland Duncan — Software Engineer Résumé",
        "/Author": "Michael Kirkland Duncan",
        "/Subject": "Professional résumé",
    })
    with open(TARGET, "wb") as out:
        writer.write(out)

print(f"{TARGET} ({len(reader.pages)} pages)")
