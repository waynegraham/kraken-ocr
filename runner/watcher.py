import os
import sys
import time
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from pdf2image import convert_from_path

DATA_DIR = Path("/workspace/data")
OUT_DIR = Path("/workspace/out")

KRAKEN_MODEL = os.environ.get("KRAKEN_MODEL", "").strip()  # empty = default model
OUTPUT_FORMAT = os.environ.get("OUTPUT_FORMAT", "txt")     # txt|hocr|alto|page
DPI = int(os.environ.get("DPI", "300"))
OVERWRITE = os.environ.get("OVERWRITE", "false").lower() == "true"

VALID_EXTS = {".pdf"}

def log(msg: str):
    print(f"[watcher] {msg}", flush=True)

def kraken_ocr_image(img_path: Path, out_path: Path, model: Optional[str]) -> None:
    cmd= ["kraken", "-i", str(img_path), str(out_path), "segment", "-bl", "ocr", "-m", "arabic_best.mlmodel"]
    # cmd = ["kraken", "ocr", "-i", str(img_path), str(out_path)]
    # format
    # if OUTPUT_FORMAT in {"hocr", "alto", "page"}:
    #     cmd.extend(["-h", OUTPUT_FORMAT])
    # model (if provided)
    # if model:
    #     cmd.extend(["--model", model])
    subprocess.run(cmd, check=True)

def convert_pdf_to_images(pdf_path: Path, tmpdir: Path) -> List[Path]:
    pages = convert_from_path(str(pdf_path), dpi=DPI)
    image_paths = []
    for i, page in enumerate(pages, start=1):
        img_path = tmpdir / f"{pdf_path.stem}_p{i:04d}.png"
        page.save(img_path)  # Pillow writes PNG
        image_paths.append(img_path)
    return image_paths

def stitch_pages(page_outputs: List[Path], stitched: Path):
    if OUTPUT_FORMAT == "txt":
        with open(stitched, "w", encoding="utf-8") as w:
            for p in sorted(page_outputs):
                with open(p, "r", encoding="utf-8", errors="ignore") as r:
                    w.write(r.read())
                    w.write("\n")
    else:
        # For XML/HTML-ish formats, provide a directory bundle and leave per-page files
        # You could add a smarter merger later if needed.
        pass

def already_done(pdf_path: Path) -> bool:
    base = OUT_DIR / pdf_path.stem
    marker = base.with_suffix(".done")
    return marker.exists()

def mark_done(pdf_path: Path):
    base = OUT_DIR / pdf_path.stem
    (base.with_suffix(".done")).write_text(str(time.time()))

def process_pdf(pdf_path: Path):
    try:
        if not pdf_path.exists():
            return
        if not OVERWRITE and already_done(pdf_path):
            log(f"Skip (already done): {pdf_path.name}")
            return

        log(f"Processing: {pdf_path.name}")
        base_out = OUT_DIR / pdf_path.stem
        base_out_dir = OUT_DIR / f"{pdf_path.stem}_pages"
        base_out_dir.mkdir(parents=True, exist_ok=True)

        # Temp dir for images
        tmpdir = OUT_DIR / f".tmp_{pdf_path.stem}"
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir(parents=True)

        # 1) PDF -> images
        images = convert_pdf_to_images(pdf_path, tmpdir)
        log(f"  Rendered {len(images)} pages at {DPI} DPI")

        # 2) Kraken OCR per page
        page_outputs = []
        for img in images:
            # each page output path
            ext = "txt" if OUTPUT_FORMAT == "txt" else OUTPUT_FORMAT
            out_page = base_out_dir / f"{img.stem}.{ext}"
            kraken_ocr_image(img, out_page, KRAKEN_MODEL)
            page_outputs.append(out_page)

        # 3) Stitch (for TXT)
        if OUTPUT_FORMAT == "txt":
            stitched = base_out.with_suffix(".txt")
            stitch_pages(page_outputs, stitched)
            log(f"  Wrote {stitched}")
        else:
            log(f"  Wrote per-page {OUTPUT_FORMAT.upper()} files in {base_out_dir}")

        # cleanup and mark done
        shutil.rmtree(tmpdir, ignore_errors=True)
        mark_done(pdf_path)
        log(f"Done: {pdf_path.name}")
    except subprocess.CalledProcessError as e:
        log(f"ERROR running kraken on {pdf_path.name}: {e}")
    except Exception as e:
        log(f"ERROR processing {pdf_path.name}: {e}")

def scan_existing():
    for p in DATA_DIR.glob("**/*"):
        if p.is_file() and p.suffix.lower() in VALID_EXTS:
            process_pdf(p)

class PDFHandler(FileSystemEventHandler):
    def on_created(self, event: FileSystemEvent):
        if not event.is_directory:
            p = Path(event.src_path)
            if p.suffix.lower() in VALID_EXTS:
                # Wait a moment for large file copy to complete
                time.sleep(1.5)
                process_pdf(p)

    def on_modified(self, event: FileSystemEvent):
        if not event.is_directory:
            p = Path(event.src_path)
            if p.suffix.lower() in VALID_EXTS:
                time.sleep(1.0)
                process_pdf(p)

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    log(f"Watching {DATA_DIR} for PDFs… (format={OUTPUT_FORMAT}, dpi={DPI})")
    scan_existing()

    observer = Observer()
    observer.schedule(PDFHandler(), str(DATA_DIR), recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(2.0)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()