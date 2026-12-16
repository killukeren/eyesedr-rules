# eyesedr-rules

Data pack for EyesEDR — read-only web EDR.

This repository contains **data only**: detection rules (YAML) and checksum manifests
(`wpcore/`). No binary, no scanner source. Updating it is a `git pull`; nothing to rebuild.

## Use

```bash
git clone https://github.com/k1l1337/eyesedr-rules.git

/usr/local/bin/eyesedr /var/www/site \
  --rules  ./eyesedr-rules/rules \
  --wpcore ./eyesedr-rules/wpcore
```

Pin a release and verify the rule fingerprint:

```bash
git -C eyesedr-rules checkout v2026.12.16
sha=$(grep '^rules:' eyesedr-rules/SHA256SUMS | sed 's/.*sha256 //')

/usr/local/bin/eyesedr /var/www/site \
  --rules ./eyesedr-rules/rules \
  --wpcore ./eyesedr-rules/wpcore \
  --expect-rules-sha "$sha"
```

`--expect-rules-sha` takes a hex prefix (min 8 chars) and exits with code 2 on mismatch,
so a modified ruleset cannot be used silently.


## Fetch without git

The scanner can download this data pack by itself and verify it:

```bash
/usr/local/bin/eyesedr fetch \
  --repo killukeren/eyesedr-rules \
  --ref  <tag-or-commit> \
  --dest /opt/eyessedr-data \
  --expect-rules-sha <hex-prefix>
```

It reads the repository tree, downloads only `rules/`, `wpcore/`, `VERSION`,
`SHA256SUMS`, then checks every file hash and the combined fingerprint; on any mismatch it
exits 2 and leaves the folder untouched. Needs `curl` on the host. Pin a commit SHA for
reproducibility (raw CDN may lag a few minutes behind a freshly moved tag).


## One-shot install

```bash
/usr/local/bin/eyesedr install --repo killukeren/eyesedr-rules --ref <commit>
# data -> /opt/eyessedr/{rules,wpcore}, verified against SHA256SUMS
/usr/local/bin/eyesedr /var/www/site --min high
```

The scanner resolves `rules/` and `wpcore/` automatically (`$EYESEDR_DATA`, `/opt/eyessedr`,
then paths next to the binary), so no flags are needed after installing.

## Contents

| Path | Meaning |
|---|---|
| `rules/php.yaml` | code execution, decoders, obfuscation, kit markers, random identifiers |
| `rules/wordpress.yaml` | auto-login, cookie gate, cloaking, `.htaccess`, fake sitemap/updater |
| `rules/structural.yaml` | PHP in uploads, `wp-config.php` inside plugins, random file names, double extensions |
| `wpcore/<version>.json` | WordPress core md5 manifest |
| `wpcore/plugins/<slug>.json` | plugin sha256 manifest (also makes files trusted) |
| `wpcore/themes/<slug>.json` | theme sha256 manifest |
| `VERSION` | ruleset date |
| `SHA256SUMS` | per-file hashes + combined fingerprint (`rules: N rule | sha256 …`) |

Rule schema:

```yaml
- id: PHP-EVAL-INPUT
  kind: regex            # regex | path | bytes | name | vars
  severity: critical     # low | medium | high | critical
  types: [".php"]
  pattern: |-
    ...
  requires: ["eval("]    # optional: all substrings must exist
  raw: true              # optional: match raw text (before fold/decode)
  first_party: true      # optional: skip inside plugins/themes/vendor
  any_zone: true         # optional: keep evaluating in third-party zones
  same_var: true         # optional: the assigned variable must really be called
  why: "short English explanation"
  samples: { bad: "...", good: "..." }   # required for kind: regex
```

## Manifests

Generated on a machine with internet, never on production:

```bash
python tools/fetch_wp_checksums.py 6.4.3 --out wpcore
python tools/fetch_plugin_checksums.py --slug wordfence --kind plugins --out wpcore
python tools/fetch_plugin_checksums.py --zip wpforms.1.9.2.zip --kind plugins --out wpcore
```

Then `python tools/sync.py` to copy `wpcore/` + `rules/` and refresh `SHA256SUMS`.

## Validate

```bash
pip install pyyaml
python tools/validate.py
```

Checks: `version: 1`, unique ids, valid kind/severity, required fields, every regex rule has
`bad` and `good` samples, manifests are well-formed, and the combined fingerprint matches
`SHA256SUMS`. CI runs the same script on every push/PR.

## Release

```bash
python tools/sync.py --version YYYY.MM.DD
git add -A && git commit -m "ruleset YYYY.MM.DD"
git tag vYYYY.MM.DD && git push origin main --tags
```

## License

MIT. Rules were derived from incident artefacts (gambling SEO / PHP webshell campaigns on
WordPress) and public scan behaviour; no proprietary code is included.
