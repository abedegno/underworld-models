"""Extract the compressed UW2 models beside their archives without overwriting edits."""
import gzip
import lzma
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    for suffix, decode in [(".gz", gzip.decompress), (".xz", lzma.decompress)]:
        for archive in root.rglob("*" + suffix):
            dest = archive.with_suffix("")
            if dest.exists():
                continue
            data = decode(archive.read_bytes())
            with dest.open("xb") as out:
                out.write(data)
            print(dest.relative_to(root))


if __name__ == "__main__":
    main()
