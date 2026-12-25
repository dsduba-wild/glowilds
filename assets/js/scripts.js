var body = document.querySelector('body')
var menuTrigger = document.querySelector('#toggle-main-menu-mobile');
var menuContainer = document.querySelector('#main-menu-mobile');

menuTrigger.onclick = function() {
    var open = menuContainer.classList.toggle('open');
    menuTrigger.classList.toggle('is-active')
    body.classList.toggle('lock-scroll')
    menuTrigger.setAttribute('aria-expanded', open)
    // The open menu covers the page: keep Tab inside it instead of on hidden content
    document.querySelectorAll('#main, .footer, .sub-footer').forEach(function(el) { el.inert = open })
}

// The menu button only exists below 768px (Bootstrap md); close the menu when the screen gets wider, e.g. a phone turned sideways
matchMedia('(min-width: 768px)').addEventListener('change', function(e) {
    if (e.matches && menuContainer.classList.contains('open')) menuTrigger.click()
})

document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && menuContainer.classList.contains('open')) {
        menuTrigger.click()
        menuTrigger.focus()
    }
})

// Contact form: send to Formspree in the background and say so on this page.
// If that fails (spam check, any error), post the form the normal way so the request is never lost. Offline, stay here and say so.
// After changing this, run `python3 design/contact_form_check.py` (needs Playwright) against `hugo server`.
var contactForm = document.querySelector('.contact-form')
if (contactForm && window.fetch) {
    // Back from Formspree's page restores this page as it was: let the visitor send again
    addEventListener('pageshow', function() { contactForm.querySelector('[type=submit]').disabled = false })
    contactForm.addEventListener('submit', function(e) {
        e.preventDefault()
        var button = contactForm.querySelector('[type=submit]')
        button.disabled = true
        fetch(contactForm.action, { method: 'POST', body: new FormData(contactForm), headers: { Accept: 'application/json' } })
            .then(function(r) {
                if (!r.ok) throw r
                contactForm.reset()
                button.disabled = false
                contactForm.querySelector('.contact-status').textContent = 'Thank you! Your request was sent. Sergei will call you back personally.'
            })
            .catch(function() {
                // Offline, a normal post would only swap this page for the browser's error page and lose what was typed
                if (!navigator.onLine) {
                    button.disabled = false
                    contactForm.querySelector('.contact-status').textContent = 'You’re offline, so your request wasn’t sent. Try again when you’re connected, or call us.'
                    return
                }
                contactForm.submit()
            })
    })
}
