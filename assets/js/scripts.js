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

// Close the menu when leaving: the Back button restores the page as it was left, with the menu still covering it
addEventListener('pagehide', function() {
    if (menuContainer.classList.contains('open')) menuTrigger.click()
})

// Contact form: send to Formspree in the background and say so on this page.
// If Formspree refuses it (spam check, any error), post the form the normal way so the request is never lost. If the connection drops, stay here and say so.
// After changing this, run `python3 design/contact_form_check.py` (needs Playwright) against `hugo server`.
var contactForm = document.querySelector('.contact-form')
if (contactForm && window.fetch) {
    // Back from Formspree's page restores this page as it was left: reset it on the way out, so the visitor can send again
    addEventListener('pagehide', function() {
        contactForm.querySelector('[type=submit]').disabled = false
        contactForm.querySelector('.contact-status').textContent = ''
    })
    contactForm.addEventListener('submit', function(e) {
        e.preventDefault()
        var button = contactForm.querySelector('[type=submit]')
        button.disabled = true
        contactForm.querySelector('.contact-status').textContent = 'Sending…'
        // No answer after 20 seconds counts as a dropped connection, so the button never stays stuck on "Sending…"
        var limit = new AbortController()
        setTimeout(function() { limit.abort() }, 20000)
        fetch(contactForm.action, { method: 'POST', body: new FormData(contactForm), headers: { Accept: 'application/json' }, signal: limit.signal })
            .then(function(r) {
                if (!r.ok) throw r
                contactForm.reset()
                button.disabled = false
                contactForm.querySelector('.contact-status').textContent = 'Thank you! Your request was sent. Sergei will call you back personally.'
            })
            .catch(function(err) {
                // No answer from Formspree: a normal post would likely end on the browser's error page, or send the request twice
                if (!(err instanceof Response)) {
                    button.disabled = false
                    contactForm.querySelector('.contact-status').textContent = 'We couldn’t confirm your request was sent. Check your connection and try again, or call us.'
                    return
                }
                contactForm.submit()
            })
    })
}

// Homepage hero: an electron cloud. Dots flash in and out where an electron of a hydrogen atom
// is likely to be found, building the orbital's shape; it changes shape every 12 seconds.
// Pauses when the hero is off screen, the tab is hidden or "Pause motion" (under the solar system) is ticked; a still picture under reduced motion.
;(function() {
    var cv = document.querySelector('.hero-cloud')
    if (!cv || !cv.getContext) return
    var x = cv.getContext('2d')
    var calm = matchMedia('(prefers-reduced-motion: reduce)').matches
    var W = 0, H = 0, R = 0, cx = 0, cy = 0, pts = [], spin = 0, shape = 0, shapeAt = 0, run = true, raf = 0
    function size() {
        var d = Math.min(2, devicePixelRatio || 1)
        W = cv.clientWidth; H = cv.clientHeight
        cv.width = W * d; cv.height = H * d; x.setTransform(d, 0, 0, d, 0, 0)
        var wide = W >= 992
        // phones: below the text, so it never sits behind the words
        cx = wide ? W * 0.74 : W * 0.5; cy = wide ? H * 0.5 : H * 0.85
        R = wide ? Math.min(W * 0.5, H) * 0.42 : Math.min(W, H) * 0.26
        if (calm || !run) still() // resizing clears the canvas
    }
    function gam(k) { var t = 0; for (var i = 0; i < k; i++) t -= Math.log(1 - Math.random()); return t }
    function dir(f) {
        for (;;) {
            var u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2, s = Math.sqrt(1 - u * u)
            if (Math.random() < f(u)) return [s * Math.cos(a), u, s * Math.sin(a)]
        }
    }
    var shapes = [
        function() { var r = gam(3) / 5.5, v = dir(function() { return 1 }); return [v[0] * r, v[1] * r, v[2] * r] },
        function() { var r = gam(5) / 9, v = dir(function(u) { return u * u }); return [v[0] * r, v[1] * r, v[2] * r] },
        function() { var r = gam(7) / 9.5, v = dir(function(u) { return Math.pow(3 * u * u - 1, 2) / 4 }); return [v[0] * r, v[1] * r, v[2] * r] }
    ]
    function dot(p, now, age, pink) {
        var cs = Math.cos(spin), sn = Math.sin(spin), ct = Math.cos(0.35), st = Math.sin(0.35)
        var a = p[0] * cs + p[2] * sn, c = -p[0] * sn + p[2] * cs, b = p[1] * ct - c * st, z = p[1] * st + c * ct
        var k = 1 / (1 + z * 0.35), al = Math.sin(Math.PI * age) * (0.55 + 0.45 * k)
        x.fillStyle = pink ? 'rgba(78,131,254,' + al + ')' : 'rgba(184,245,208,' + al + ')'
        x.beginPath(); x.arc(cx + a * R * k, cy - b * R * k, (pink ? 3.4 : 2.6) * k, 0, 7); x.fill()
    }
    function nucleus() {
        var g = x.createRadialGradient(cx, cy, 0, cx, cy, R * 0.16)
        g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(0.25, 'rgba(184,245,208,.5)'); g.addColorStop(1, 'rgba(184,245,208,0)')
        x.fillStyle = g; x.beginPath(); x.arc(cx, cy, R * 0.16, 0, 7); x.fill()
    }
    function still() {
        x.clearRect(0, 0, W, H); nucleus(); x.globalCompositeOperation = 'lighter'
        for (var i = 0; i < 160; i++) dot(shapes[0](), 0, 0.5, Math.random() < 0.18)
        x.globalCompositeOperation = 'source-over'
    }
    function frame(now) {
        raf = 0
        if (!run) return
        if (!shapeAt) shapeAt = now
        if (now - shapeAt > 12000) { shape = (shape + 1) % 3; shapeAt = now }
        x.clearRect(0, 0, W, H); spin += 0.002; nucleus()
        for (var i = 0; i < 4; i++) pts.push({ p: shapes[shape](), t: now, l: 300 + Math.random() * 700, pk: Math.random() < 0.18 })
        x.globalCompositeOperation = 'lighter'
        var keep = []
        for (var j = 0; j < pts.length; j++) {
            var d = pts[j], age = (now - d.t) / d.l
            if (age < 1) { keep.push(d); dot(d.p, now, age, d.pk) }
        }
        pts = keep
        x.globalCompositeOperation = 'source-over'
        raf = requestAnimationFrame(frame)
    }
    function go() { if (!calm && run && !raf) raf = requestAnimationFrame(frame) }
    new ResizeObserver(size).observe(cv)
    size()
    if (calm) return
    var seen = true, pause = document.querySelector('.solar-pause input')
    function update() { run = seen && !document.hidden && !(pause && pause.checked); go() }
    new IntersectionObserver(function(e) { seen = e[0].isIntersecting; update() }).observe(cv)
    document.addEventListener('visibilitychange', update)
    if (pause) pause.addEventListener('change', update)
    update()
})()
