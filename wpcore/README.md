# wpcore/ — manifest integritas

Folder ini memuat manifest checksum, bukan kode program. Format JSON:

```
wpcore/<versi>.json            core WordPress          {"version":"6.4.3","files":{"wp-admin/admin.php":"<md5>"}}
wpcore/plugins/<slug>.json     satu plugin              {"slug":"hello","version":"1.7","files":{"hello.php":"<sha256>"}}
wpcore/themes/<slug>.json      satu tema                {"slug":"twenty","version":"1.2","files":{"functions.php":"<sha256>"}}
```

Dipakai scanner:

```bash
eyesedr /var/www/situs --rules ./eyessedr-rules/rules --wpcore ./eyessedr-rules/wpcore
```

- core: md5 dibandingkan dengan manifest resmi → `WPCORE-MODIFIED/MISSING/EXTRA`
- plugin/tema: sha256 → file cocok = trusted (rule pola dilewati), beda = `PLUGIN-MODIFIED`,
  file asing = `PLUGIN-EXTRA`

## Cara membuat (di mesin yang punya internet, bukan server produksi)

Dari repo scanner (bukan repo ini):

```bash
# core WordPress
python tools/fetch_wp_checksums.py 6.4.3 --out wpcore

# plugin dari wordpress.org
python tools/fetch_plugin_checksums.py --slug wordfence --kind plugins --out wpcore

# plugin premium dari zip rilis
python tools/fetch_plugin_checksums.py --zip wpforms.1.9.2.zip --kind plugins --out wpcore
```

Lalu sinkronkan ke repo ini dengan `python tools/sync.py`, commit, dan tag.
