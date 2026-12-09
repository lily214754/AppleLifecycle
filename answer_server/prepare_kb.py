#!/usr/bin/env python3
"""Make a downloaded KB package runnable where it now lives: replace the __KB_ROOT__ placeholder that
tools/build_answer_server_package.py wrote into text files with this folder's real path. Idempotent:
a marker records the root it was prepared for, and a moved folder is re-prepared from the old root.

    python3 prepare_kb.py /kb
"""
import json, sys
from pathlib import Path

TOKEN = "__KB_ROOT__"
TEXT_EXT = {".json", ".jsonl", ".md", ".yaml", ".yml", ".txt", ".csv"}


def main() -> int:
    root = Path(sys.argv[1]).resolve()
    marker = root / ".kb_prepared.json"
    old = json.loads(marker.read_text())["root"] if marker.exists() else TOKEN
    if old == str(root):
        print(f"KB already prepared for {root}"); return 0
    n = 0
    for p in root.rglob("*"):
        if p.suffix.lower() not in TEXT_EXT or not p.is_file() or p.is_symlink(): continue
        b = p.read_bytes()
        if old.encode() in b:
            p.write_bytes(b.replace(old.encode(), str(root).encode())); n += 1
    import sqlite3
    for p in root.rglob("*.sqlite"):                    # paths stored in a database's meta table
        try:
            con = sqlite3.connect(p)
            if con.execute("SELECT count(*) FROM meta WHERE value LIKE ?", (f"%{old}%",)).fetchone()[0]:
                con.execute("UPDATE meta SET value=replace(value, ?, ?)", (old, str(root))); con.commit(); n += 1
            con.close()
        except sqlite3.Error:
            pass
    marker.write_text(json.dumps({"root": str(root), "files": n}))
    print(f"KB prepared for {root}: {n} files updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
