"""Stiahne PDF dokumenty uvedené v data/pdfs/zdroje.json.

Pozn.: PDF sú v repozitári už uložené, skript slúži na ich obnovenie alebo aktualizáciu.

Preskočí súbory, ktoré už existujú. Každý stiahnutý súbor overí podľa hlavičky
"%PDF-" (niektoré servery posielajú nesprávny Content-Type).

Spustenie:  python scripts/stiahni_pdf.py
"""
import json
import sys
import urllib.request
from pathlib import Path

PDF_DIR = Path(__file__).resolve().parent.parent / "data" / "pdfs"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "application/pdf,*/*",
}


def download(url: str, target: Path, extra_headers: dict | None = None) -> None:
    req = urllib.request.Request(url, headers={**HEADERS, **(extra_headers or {})})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if not data.startswith(b"%PDF-"):
        raise ValueError(f"server nevrátil PDF (HTTP {resp.status}, {len(data)} B)")
    target.write_bytes(data)


def main() -> int:
    failed = 0
    for src in json.loads((PDF_DIR / "zdroje.json").read_text(encoding="utf-8")):
        target = PDF_DIR / src["subor"]
        if target.exists():
            print(f"  [{src['id']:>2}] už existuje  {target.name}")
            continue
        try:
            # EUR-Lex blokuje skripty – vtedy sa sťahuje z Úradu pre publikácie EÚ (url_stiahnutie)
            download(src.get("url_stiahnutie", src["url"]), target, src.get("hlavicky"))
            print(f"  [{src['id']:>2}] stiahnuté   {target.name} ({target.stat().st_size / 1e6:.1f} MB)")
        except Exception as e:
            failed += 1
            print(f"  [{src['id']:>2}] CHYBA       {target.name}: {e}\n        stiahni ručne: {src['url']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
