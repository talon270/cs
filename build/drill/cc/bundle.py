"""
CC · BUNDLE
Packs xcc's compiler, headers and C library as the page embeds them: one gzip
blob as base64, and a manifest {path: [offset, length]} into the unpacked
blob. The layout is xcc's own src/wcc/www/lib_list.json: /usr/bin/cc,
/usr/include, /usr/lib. Run it on a checkout built as SOURCE.md says.

    python3 build/drill/cc/bundle.py <xcc checkout>     -> build/drill/cc/bundle.json

The output means: these exact files, byte for byte, are what the page runs.
SOURCE.md records their sha256; build_drill.py embeds bundle.json as it is.
"""

from __future__ import annotations

import base64
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    files: dict[str, bytes] = {}

    def walk(node: dict, prefix: str) -> None:
        for name, v in node.items():
            if isinstance(v, dict):
                walk(v, f"{prefix}/{name}")
            else:
                files[f"{prefix}/{name}"] = (src / v).read_bytes()

    walk(json.loads((src / "src/wcc/www/lib_list.json").read_text()), "")
    blob, manifest = bytearray(), {}
    for p in sorted(files):
        manifest[p] = [len(blob), len(files[p])]
        blob += files[p]
    # mtime=0 so the same files give the same bytes, and the page does not change on a rebuild.
    gz = gzip.compress(bytes(blob), 9, mtime=0)
    b64 = base64.b64encode(gz).decode()
    (HERE / "bundle.json").write_text(json.dumps({"manifest": manifest, "b64": b64}, separators=(",", ":")) + "\n")
    print(f"{len(files)} files, {len(blob):,} B raw, {len(gz):,} B gzip, {len(b64):,} B base64")
    for p in ("/usr/bin/cc", "/usr/lib/wcrt0.a", "/usr/lib/wlibc.a"):
        print(f"  {p}: {len(files[p]):,} B, sha256 {hashlib.sha256(files[p]).hexdigest()[:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
