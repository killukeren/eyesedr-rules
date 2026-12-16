# eyesedr-rules

Ruleset untuk [EyesEDR](https://github.com/k1l1337/eyesedr) — read-only web EDR.
Rules di sini adalah **data**, bukan kode: binary tidak perlu di-rebuild untuk memakai versi baru.

## Pakai

```bash
git clone https://github.com/k1l1337/eyesedr-rules.git
/usr/local/bin/eyesedr /var/www/situs --rules ./eyesedr-rules/rules
```

Atau pin ke versi tertentu + cocokkan sidik jari:

```bash
git -C eyesedr-rules checkout v2026.12.16
sha=$(grep '^rules:' eyesedr-rules/SHA256SUMS | sed 's/.*sha256 //')
/usr/local/bin/eyesedr /var/www/situs --rules eyesedr-rules/rules \
  --expect-rules-sha "$sha"
```

`--expect-rules-sha` menerima prefix ≥8 hex; kalau tidak cocok, biner berhenti dengan exit 2.
Jadi rules yang diambil dari GitHub tidak bisa diganti diam-diam tanpa ketahuan.

## Isi

| File | Cakupan |
|---|---|
| `rules/php.yaml` | eksekusi kode, decoder, obfuscation, marker kit, nama variabel |
| `rules/wordpress.yaml` | auto-login, cookie gate, cloaking, `.htaccess`, sitemap palsu, updater palsu |
| `rules/structural.yaml` | PHP di uploads, `wp-config.php` di folder plugin, nama file acak, ekstensi ganda |

Skema per rule (lihat juga `tools/validate.py`):

```yaml
- id: PHP-EVAL-INPUT
  kind: regex          # regex | path | bytes | name | vars
  severity: critical   # low | medium | high | critical
  types: [".php"]
  pattern: |-
    ...
  requires: ["eval("]  # opsional: semua substring wajib ada
  raw: true            # opsional: cocokkan teks mentah (sebelum decode)
  first_party: true    # opsional: lewati di plugins/themes/vendor
  any_zone: true       # opsional: tetap dinilai di zona third-party
  same_var: true       # opsional: variabel harus benar-benar dipanggil
  why: "short English explanation"
  samples: { bad: "...", good: "..." }   # wajib untuk kind regex
```

## Versi

- Tag git: `vYYYY.MM.DD`
- `VERSION` berisi tanggal ruleset
- `SHA256SUMS` berisi hash per file + sidik jari gabungan yang dicetak biner
  (`rules: 65 rule | sha256 ...`)

## Validasi

```bash
pip install pyyaml
python tools/validate.py
```

CI (`.github/workflows/validate.yml`) menjalankan validasi ini pada setiap push/PR.
Untuk sinkron dari repo utama: `python tools/sync.py` (menyalin YAML + memperbarui `SHA256SUMS`/`VERSION`).

## Lisensi

MIT. Rules ditulis dari analisis korpus insiden (payload judol/webshell WordPress) dan
perilaku pemindaian publik; tidak memuat kode berlisensi proprietary.
