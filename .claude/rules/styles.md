---
paths:
  - "assets/**"
  - "layouts/**"
---

- **Styles:** `assets/scss/style.scss` imports a trimmed Bootstrap (`_bootstrap-lite.scss`). Brand overrides are at the bottom of `style.scss`, and `$primary` is in `_bootstrap-variables.scss`. The look is a light "studio" style: `$fog` page, `$ink` text, `$line` hairlines, `$deep` for the dark sections and footer, one self-hosted font (Geist, `_fonts.scss`), big tight `.display` headlines, `.kicker` labels and numbered `.service-row` rows (homepage) / `.service-detail` (Services page). `$spacers` in `_bootstrap-variables.scss` lists only the spacing sizes the templates use (each becomes inlined pt-/pb-/mt-/mb- classes): add a size there before using a new one. In page text (`.content`), headings and list numbers take the WILD colors in turn and bullet points are tinted cards. Body text is 18px and near-black (`$muted` is only slightly lighter than `$ink`), because many readers are older: no small gray text. Elsewhere WILD colors are accents only; no scroll animations, to keep Lighthouse high. Sass is compiled with Dart Sass (set in `baseof.html`); Bootstrap's old-syntax deprecation warnings are silenced there on purpose.
