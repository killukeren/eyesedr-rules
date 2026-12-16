#!/usr/bin/env python3
"""Validasi ruleset tanpa butuh biner eyesedr.

Cek: version==1, id unik, field wajib, setiap rule regex punya samples bad+good,
opsi boolean valid, dan hitung fingerprint gabungan (harus sama dengan SHA256SUMS).

    pip install pyyaml
    python tools/validate.py
"""
import glob, hashlib, os, re, sys

try:
    import yaml
except ImportError:
    print("butuh pyyaml: pip install pyyaml"); sys.exit(2)

KINDS = {"regex", "path", "bytes", "name", "vars"}
SEV = {"low", "medium", "high", "critical"}
BOOL_KEYS = {"first_party", "any_zone", "raw", "random", "same_var"}
STR_KEYS = {"why", "requires"}


def fingerprint(paths):
    h = hashlib.sha256()
    count = 0
    for p in paths:
        data = open(p, "rb").read().replace(b"\r\n", b"\n")
        h.update(os.path.basename(p).encode())
        h.update(b"\0")
        h.update(data)
        count += data.count(b"- id:")
    return count, h.hexdigest()


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    paths = sorted(glob.glob(os.path.join(root, "rules", "*.yaml")))
    if not paths:
        print("no rules found"); return 2

    errors, ids = [], {}
    for p in paths:
        doc = yaml.safe_load(open(p, encoding="utf-8"))
        if doc.get("version") != 1:
            errors.append("%s: version must be 1" % os.path.basename(p))
        for r in doc.get("rules", []):
            rid = r.get("id", "")
            if not rid:
                errors.append("%s: rule without id" % os.path.basename(p)); continue
            if rid in ids:
                errors.append("%s: duplicate id %s (also in %s)" % (os.path.basename(p), rid, ids[rid]))
            ids[rid] = os.path.basename(p)
            if r.get("kind") not in KINDS:
                errors.append("%s %s: bad kind %r" % (os.path.basename(p), rid, r.get("kind")))
            if r.get("severity") not in SEV:
                errors.append("%s %s: bad severity %r" % (os.path.basename(p), rid, r.get("severity")))
            for k in BOOL_KEYS:
                if k in r and not isinstance(r[k], bool):
                    errors.append("%s %s: %s must be boolean" % (os.path.basename(p), rid, k))
            for k in STR_KEYS:
                if k in r and not isinstance(r[k], (str, list)):
                    errors.append("%s %s: %s must be string/list" % (os.path.basename(p), rid, k))
            if r.get("kind") == "regex":
                s = r.get("samples") or {}
                if not s.get("bad") or not s.get("good"):
                    errors.append("%s %s: regex rule needs samples.bad and samples.good" % (os.path.basename(p), rid))
                try:
                    re.compile(r.get("pattern") or "")
                except re.error as e:
                    # python re != rust regex; hanya peringatan keras untuk pola jelas rusak
                    errors.append("%s %s: pattern invalid for python re (%s)" % (os.path.basename(p), rid, e))

    count, fp = fingerprint(paths)

    sums = os.path.join(root, "SHA256SUMS")
    if os.path.isfile(sums):
        for line in open(sums, encoding="utf-8"):
            if line.startswith("rules: "):
                want = line.strip().split("sha256 ")[-1]
                if want != fp:
                    errors.append("SHA256SUMS fingerprint %s != computed %s (run tools/sync.py)" % (want, fp))

    # wpcore manifests (opsional): harus JSON dengan field "files"
    import json
    wp = os.path.join(root, "wpcore")
    manifests = 0
    if os.path.isdir(wp):
        for b, _, fs in os.walk(wp):
            for f in fs:
                if not f.endswith(".json"):
                    continue
                path = os.path.join(b, f)
                try:
                    doc = json.load(open(path, encoding="utf-8"))
                except Exception as e:
                    errors.append("wpcore/%s: invalid json (%s)" % (f, e)); continue
                files = doc.get("files") if isinstance(doc, dict) else None
                if not isinstance(files, dict) or not files:
                    errors.append("wpcore/%s: missing non-empty 'files' map" % f)
                elif not all(isinstance(v, str) and len(v) >= 32 for v in files.values()):
                    errors.append("wpcore/%s: values must be hex digests" % f)
                else:
                    manifests += 1

    if errors:
        print("FAIL (%d):" % len(errors))
        for e in errors[:40]:
            print("  -", e)
        return 1
    print("ok: %d rules, %d rule files, %d manifests, fingerprint %s" % (count, len(paths), manifests, fp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
