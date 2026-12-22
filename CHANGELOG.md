# Changelog

## 2026.12.22
- Manifests tema (13): envo-storefront, hestia, ipsum, magazinenp, onepress,
  rectified-magazine, tech-review-blog, twentynineteen, twentytwentyfive,
  twentytwentyfour, twentytwentyone, twentytwentythree, twentytwentytwo.
  Catatan: hestia versinya tidak terbaca dari header zip (version "?"), manifest tetap
  dipakai untuk trust; kalau update tema, regenerasi manifest.

## 2026.12.16
- Manifests: core WordPress 7.2 (4,127 files) + 18 plugin wp.org (akismet, wordfence,
  wpforms-lite, contact-form-7, tablepress, otter-blocks, optimole-wp, webp-uploads,
  ultimate-post, premium-addons-for-elementor, ml-slider, eps-301-redirects,
  mailchimp-for-wp, coming-soon, custom-post-type-ui, themeisle-companion,
  mantrabrain-starter-sites, blog-designer-pack).
  Plugin/tema tanpa rilis publik (premium / folder hasil injeksi) sengaja tidak dibuatkan.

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
