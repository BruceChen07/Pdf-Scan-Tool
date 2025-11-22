import argparse
import subprocess
import sys
import shutil
import tempfile
from pathlib import Path
from datetime import datetime


def find_pdfs(input_dir: Path) -> list[Path]:
    return [p for p in input_dir.rglob("*.pdf") if p.is_file()]


def ensure_dir(d: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> tuple[bool, str, str]:
    try:
        cp = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=False)
        return cp.returncode == 0, cp.stdout, cp.stderr
    except FileNotFoundError:
        return False, "", "command not found"


def candidate_commands(pdf: Path, out_dir: Path) -> list[list[str]]:
    return [
        ["mineru", "-p", str(pdf), "-o", str(out_dir), "-b", "pipeline", "-m", "auto", "-f", "False"],
        ["mineru", "-p", str(pdf), "-o", str(out_dir)],
        ["mineru", "-p", str(pdf), "-o", str(out_dir), "-b", "pipeline", "-m", "auto"],
        ["mineru", "-p", str(pdf), "-o", str(out_dir), "-b", "vlm-transformers"],
        ["magic-pdf", "--input", str(pdf), "--output", str(out_dir)],
        ["magic-pdf", "-i", str(pdf), "-o", str(out_dir)],
    ]


def search_md(out_dir: Path, pdf_basename: str) -> Path | None:
    md_files = list(out_dir.rglob("*.md"))
    md_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for p in md_files:
        if pdf_basename.lower() in p.name.lower():
            return p
    return md_files[0] if md_files else None


def search_default_md(pdf_basename: str) -> Path | None:
    tmp = Path(tempfile.gettempdir())
    candidates = [tmp / "magic-pdf", tmp / "mineru", Path("/tmp/magic-pdf")] if sys.platform != "win32" else [tmp / "magic-pdf", tmp / "mineru"]
    for base in candidates:
        if base.exists():
            md_files = list(base.rglob("*.md"))
            md_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            for p in md_files:
                if pdf_basename.lower() in p.name.lower():
                    return p
            if md_files:
                return md_files[0]
    return None


def convert_pdf(pdf: Path, out_dir: Path) -> Path:
    ensure_dir(out_dir)
    tried = []
    for cmd in candidate_commands(pdf, out_dir):
        ok, out, err = run(cmd)
        tried.append((cmd, ok, out, err))
        if ok:
            break
    md_path = search_md(out_dir, pdf.stem)
    if md_path is None:
        md_path = search_default_md(pdf.stem)
    if md_path is None:
        reason = "; ".join([f"{' '.join(c)} => {'ok' if o else 'fail'}" for c, o, _, _ in tried])
        raise RuntimeError(f"Failed to convert {pdf.name} with MinerU/magic-pdf. Tried: {reason}")
    target = out_dir / f"{pdf.stem}.md"
    if md_path.resolve() != target.resolve():
        ensure_dir(target.parent)
        shutil.copy2(md_path, target)
    return target


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(Path("src").resolve()))
    ap.add_argument("--output", default=str(Path("output").resolve()))
    ap.add_argument("--fail-on-missing", action="store_true")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    in_dir = Path(args.input)
    out_dir = Path(args.output)
    if not in_dir.exists():
        print(f"Input directory not found: {in_dir}")
        return 2
    pdfs = find_pdfs(in_dir)
    if not pdfs:
        print(f"No PDFs found under {in_dir}")
        if args.fail_on_missing:
            return 2
        return 0
    ensure_dir(out_dir)
    results: list[tuple[Path, Path | None, str]] = []
    for pdf in pdfs:
        try:
            md = convert_pdf(pdf, out_dir)
            results.append((pdf, md, "ok"))
            print(f"Converted: {pdf} -> {md}")
        except Exception as e:
            results.append((pdf, None, str(e)))
            print(f"Failed: {pdf} -> {e}")
    succeeded = [r for r in results if r[1] is not None]
    print(f"Done at {datetime.now().isoformat()} | {len(succeeded)}/{len(results)} succeeded")
    return 0 if succeeded else 1


if __name__ == "__main__":
    sys.exit(main())