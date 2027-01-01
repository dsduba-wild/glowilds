---
paths:
  - "layouts/partials/seo.html"
  - "layouts/partials/meta-default.html"
  - "layouts/home.llms.txt"
  - "content/_index.md"
  - "data/contact.yaml"
---

- **Meta and SEO:** `layouts/partials/seo.html` adds the canonical link, homepage-only business JSON-LD built from `data/contact.yaml`, on service and industry pages a breadcrumb trail plus a `Service` block with the same towns (industry pages add the industry as `audience`), and on /about/ an `AboutPage` with the founder (`owner`) as a Person. The blocks link by `@id`: the business is `<baseURL>#business`, the founder `<baseURL>about/#founder`. Opening hours go into that JSON-LD only when written like `8:00am`; other values are skipped. `/llms.txt` (a plain-text summary for AI assistants) is built from `layouts/home.llms.txt`. Every page, the homepage included, gets its `<meta>` tags from `layouts/partials/meta-default.html`; the homepage's description and `seoTitle` are in `content/_index.md`.
