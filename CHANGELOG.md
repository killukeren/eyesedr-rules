# Changelog

## 2026.12.16
- Kit baru dari insiden TGR: `MARKER-COMMENT-RANDOM`, `PHP-COOKIE-ARITH`,
  `PHP-SCRIPT-INJECT`, `PHP-ESCAPED-OPEN-TAG`, `PLUGIN-WPCONFIG`,
  `NAME-DIGIT-SUFFIX`, `PLUGIN-REMOTE-UPDATER`.
- Rule obfuscation umum (`PHP-ESCAPE-OBF`, `PHP-UNICODE-ESC`, `PHP-ENTITY-OBF`)
  dibatasi ke kode first-party agar tidak false positive pada plugin sah
  (BOM, regex karakter, entitas di string terjemahan).
- Pattern `PHP-EVAL-INPUT`, `PHP-CMD-INPUT`, `PHP-CALLUSERFUNC` dipertajam ke
  superglobal request (`$_GET/POST/REQUEST/COOKIE/FILES/SERVER`).
- `WP-AUTHBYPASS` kini wajib digerbangi request; tak lagi kena `wp_set_auth_cookie`
  di core/plugin bertanda tangan.
