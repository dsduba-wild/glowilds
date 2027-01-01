---
paths:
  - "layouts/partials/cta.html"
  - "layouts/contact/**"
  - "assets/js/**"
  - "design/contact_form_check.py"
---

- **Booking button:** `layouts/partials/cta.html` (the button plus an "or call" tap-to-call link while `data/contact.yaml` has a phone), called as `{{ partial "cta.html" "<spacing class>" }}` from the homepage hero and the service and industry pages; banner pages get it with `"cta" true` in the `hero-image-setheight.html` dict (About). The contact form's submit button has its own copy of the label. `assets/js/scripts.js` sends the form to Formspree in the background and shows a thank-you line; if Formspree refuses it, it posts the form normally, so a request is never lost; if the connection fails it stays on the page, keeps the answers and says so. Check it with `python3 design/contact_form_check.py` (Playwright, against `hugo server`; sends nothing to Formspree; CI runs it before every deploy).
