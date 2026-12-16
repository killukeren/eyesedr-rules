#!/usr/bin/env python3
"""Salin rules dari sumber (../eyesedr/rules) ke repo ini + buat SHA256SUMS & VERSION.

Dipanggil dari root repo rules:

    python tools/sync.py [--source ../../eyesedr/rules] [--version 2026.12.16]

Yang dihasilkan:
    rules/*.yaml        salinan apa adanya
    VERSION             tanggal/versi ruleset
    SHA256SUMS          sha256 per file + fingerprint gabungan (sama dengan `--expect-rules-sha`)
"""
import argparse, hashlib, os, shutil, sys, datetime

FILES = ("php.yaml", "structural.yaml", "wordpress.yaml")


def fingerprint(paths):
    h = hashlib.sha256()
    count = 0
    for p in paths:
        data = open(p, "rb").read()
        h.update(os.path.basename(p).encode())
        h.update(b"\0")
        h.update(data)
        count += data.count(b"- id:")
    return count, h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--source",
        default=os.path.join(os.path.dirname(__file__), "..", "..", "eyesedr", "rules"),
    )
    ap.add_argument("--version", default=datetime.date.today().isoformat())
    a = ap.parse_args()

    src = os.path.abspath(a.source)
    dst = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "rules"))
    if not os.path.isdir(src):
        print("source rules not found: %s" % src); return 1
    os.makedirs(dst, exist_ok=True)

    copied = []
    for name in FILES:
        s = os.path.join(src, name)
        if not os.path.isfile(s):
            print("missing: %s" % s); return 1
        shutil.copyfile(s, os.path.join(dst, name))
        copied.append(os.path.join(dst, name))

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    with open(os.path.join(root, "VERSION"), "w", encoding="utf-8") as fh:
        fh.write(a.version + "\n")

    count, fp = fingerprint(copied)
    lines = ["# sha256 per file", ""]
    for p in copied:
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        lines.append("%s  rules/%s" % (h, os.path.basename(p)))
    lines += ["", "# fingerprint gabungan (kunci --expect-rules-sha)", "rules: %d rule | sha256 %s" % (count, fp), ""]
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("synced %d files, version %s, fingerprint %s" % (len(copied), a.version, fp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
