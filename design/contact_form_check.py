"""Check the contact form script (assets/js/scripts.js) without sending anything to Formspree.

Usage: hugo server, then  python3 design/contact_form_check.py [contact page URL]   (needs: pip install playwright)
A fake Formspree first accepts (the page must say it is sending, then thank the visitor and clear the form), then refuses
(the form must fall back to a normal post, so the request still goes through). Last, the connection fails: with the
browser offline, while it still says it is online, and with no answer at all for 20 seconds (the page must stay put, keep
the answers and say so). Also: sending while the page is still loading must not bring the button back early.
"""
import shutil
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:1313/contact/"
FIELDS = {"#cf-name": "Test", "#cf-email": "t@example.com", "#cf-business": "Biz", "#cf-phone": "720", "#cf-message": "hi"}

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))  # system Chromium if present, else Playwright's
    for status in (200, 403):
        page = browser.new_page()
        seen = []
        held = []

        def fake_formspree(route, req, seen=seen, held=held):
            seen.append(req.resource_type)
            if req.resource_type == "fetch":
                held.append(route)  # answered below, after checking the "Sending…" line
            else:
                route.fulfill(status=200, content_type="text/html", body="formspree page")

        page.route("https://formspree.io/**", fake_formspree)
        page.goto(URL)
        for field, value in FIELDS.items():
            page.fill(field, value)
        page.click(".contact-submit")
        page.wait_for_timeout(500)
        assert "Sending" in page.inner_text(".contact-status"), "no sending line"
        held[0].fulfill(status=status, content_type="application/json", body="{}")
        page.wait_for_timeout(1500)
        if status == 200:
            assert seen == ["fetch"], seen
            assert "sent" in page.inner_text(".contact-status"), "no thank-you line"
            assert page.input_value("#cf-name") == "", "form not cleared"
        else:
            assert seen == ["fetch", "document"], seen
            assert page.url.startswith("https://formspree.io/"), page.url
        print(f"Formspree {status}: ok")

    # Sent before the page has finished loading (slow banner): the button stays off, so the request can't go out twice
    page = browser.new_page()
    banner = []
    page.route("**/hero-contact.svg", lambda route: banner.append(route))
    page.route("https://formspree.io/**", lambda route: None)
    page.goto(URL, wait_until="domcontentloaded")
    for field, value in FIELDS.items():
        page.fill(field, value)
    page.click(".contact-submit", no_wait_after=True)
    assert banner, "the banner was not held back, so this checks nothing"
    banner[0].abort()
    page.wait_for_load_state("load")
    page.wait_for_timeout(300)
    assert page.is_disabled(".contact-submit"), "button back on while sending"
    assert "Sending" in page.inner_text(".contact-status"), "sending line gone"
    print("Sent while loading: ok")

    # No connection: stay on the page, keep what was typed, say so
    for case in ("Offline", "Dropped connection", "No answer"):
        page = browser.new_page()
        page.clock.install()  # lets the "No answer" case skip the 20-second wait
        page.route("https://formspree.io/**", lambda route: None if case == "No answer" else route.abort("connectionreset"))
        page.goto(URL)
        for field, value in FIELDS.items():
            page.fill(field, value)
        page.context.set_offline(case == "Offline")
        page.click(".contact-submit")
        if case == "No answer":
            page.wait_for_timeout(500)
            assert "Sending" in page.inner_text(".contact-status"), "gave up too early"
            page.clock.fast_forward(20000)
        page.wait_for_timeout(1500)
        assert page.url == URL, page.url
        assert "try again" in page.inner_text(".contact-status"), "no try-again line"
        assert page.input_value("#cf-name") == "Test", "form lost what was typed"
        assert page.is_enabled(".contact-submit"), "button still disabled"
        print(f"{case}: ok")
    browser.close()
