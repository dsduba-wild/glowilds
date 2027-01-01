---
paths:
  - "content/blog/**"
  - "layouts/blog/**"
---

- **Blog:** posts are `content/blog/<section>/<post>.md` (sections: business, laptops, finds; their order is `weight` in each `_index.md`), with `title`, `description` and `date`. `layouts/blog/list.html` makes /blog/ and the section pages, `layouts/blog/single.html` the posts. A post ends with the computer repair line, or with the booking button when it sets `cta: true`. A fact list is written as a Markdown definition list (`Made by` / `: IBM`). The footer links to /blog/.
