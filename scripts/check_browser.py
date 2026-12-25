#!/usr/bin/env python3
"""Chromium smoke tests against the staged site; no live credentials or external APIs."""
import functools
import http.server
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = "http://127.0.0.1:" + str(server.server_port)

def run(browser, width, height):
    context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
    # Offline dependencies: only same-origin website requests are allowed.
    context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base + "/") else route.abort())
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    def visit(name):
        response = page.goto(base + "/" + name, wait_until="load")
        assert response and response.ok, name
    social_urls = ["https://www.youtube.com/@visnebahcesitv","https://www.instagram.com/visnebahcesitv/","https://www.facebook.com/1445078068697876/","https://www.tiktok.com/@visnebahcesitv"]
    def assert_social_links(selector):
        nav = page.locator(selector)
        expect(nav).to_have_count(1)
        expect(nav.locator("a")).to_have_count(4)
        actual = nav.locator("a").evaluate_all("(links)=>links.map(a=>a.href)")
        assert actual == social_urls, f"Social destinations mismatch: {selector} {actual}"
        assert nav.locator("a").evaluate_all("""links=>links.every(a=>a.target==='_blank'&&a.relList.contains('noopener')&&a.relList.contains('noreferrer')&&a.getBoundingClientRect().height>=44)"""), f"Social link accessibility/security: {selector}"
        assert nav.evaluate("el=>el.scrollWidth <= el.clientWidth + 2"), f"Social links overflow: {selector}"
    for file in sorted(SITE.glob("*.html")):
        visit(file.name)
        expect(page.locator("h1")).to_have_count(1)
        assert page.locator("meta[http-equiv=\"Content-Security-Policy\"]").count() == 1, file.name
        assert page.evaluate("""() => Array.from(document.querySelectorAll(\'a[target="_blank"]\')).every(a => a.relList.contains("noopener"))"""), file.name
        assert page.evaluate("document.querySelector('script[src=\"script.js\"]') !== null"), file.name
        if page.locator("#site-nav").count():
            expect(page.locator('#site-nav a[href="videolar.html"]')).to_have_count(1)
        if page.locator("footer").count():
            assert_social_links(".vb-footer-social")
            expect(page.locator('.site-footer-v3 a[href="videolar.html"]')).to_have_count(1)
        # Light article headers must not retain the legacy dark overlay.
        cover = page.locator(".v28-article-hero")
        if cover.count():
            assert cover.evaluate("""el => {
                const css = getComputedStyle(el);
                const overlay = getComputedStyle(el, '::before');
                const h1 = getComputedStyle(el.querySelector('h1'));
                return css.backgroundColor === 'rgb(233, 240, 229)' &&
                    css.backgroundImage === 'none' &&
                    (overlay.display === 'none' || overlay.content === 'none' || overlay.content === 'normal') &&
                    h1.color === 'rgb(36, 60, 44)';
            }"""), f"Article cover contrast regression: {file.name}"
    visit("index.html")
    hero = page.locator(".v28-hero-img")
    page.wait_for_function("(el) => el.complete && el.naturalWidth > 0", arg=hero.element_handle())
    assert hero.evaluate("(el) => /visne-bahcesi-hero-(400|800|1200)\\.webp$/.test(el.currentSrc)"), "Responsive hero image not selected"
    assert page.evaluate("!performance.getEntriesByType('resource').some(e => e.name.includes('visne-bahcesi-hero.png'))"), "Legacy full-size hero requested"
    expect(page.locator("[data-search-controls]")).to_be_visible()
    query = page.locator("#site-search-input")
    query.fill("gubreleme")
    expect(page.locator('[data-search-results] a[href="gubreleme.html"]')).to_be_visible()
    query.fill("KUTAHYA")
    expect(page.locator('[data-search-results] a[href="visne-profil-kutahya.html"]')).to_be_visible()
    query.fill("video kutuphanesi")
    expect(page.locator('[data-search-results] a[href="videolar.html"]')).to_be_visible()
    query.fill("Menemen")
    expect(page.locator("[data-search-more]")).to_be_visible()
    page.locator("[data-search-more]").click()
    assert page.locator("[data-search-results] a").count() >= 11
    query.fill("<script>never-execute</script>")
    expect(page.locator("[data-search-status]")).to_contain_text("Sonuç bulunamadı")
    page.locator("[data-search-clear]").click()
    expect(query).to_have_value("")
    expect(page.locator("[data-search-results]")).to_be_hidden()
    # A direct search link is available in the hero; section order also matches keyboard order.
    expect(page.locator('.hero-actions a[href="#site-search"]')).to_be_visible()
    expect(page.locator(".v3-daily-grid > section").first).to_have_attribute("id", "bugun-bahcede")
    assert page.locator("#today-local-date").get_attribute("datetime").count("-") == 2
    assert page.locator("#today-local-date").inner_text() != "Bugün"
    assert page.locator(".home-quick-links a > span").count() == 0
    assert page.locator(".topic-card .topic-number").count() == 0
    if width <= 1100:
        shortcut = page.locator(".home-search-shortcut")
        expect(shortcut).to_be_visible()
        page.locator(".menu-button").click()
        expect(page.locator("#site-nav")).to_have_class(__import__("re").compile(r"\bopen\b"))
        shortcut.click()
        expect(page.locator(".menu-button")).to_have_attribute("aria-expanded", "false")
        expect(page).to_have_url(__import__("re").compile(r"#site-search$"))
        page.wait_for_function("(el) => el.getBoundingClientRect().top >= 0 && el.getBoundingClientRect().top < 200", arg=page.locator("#site-search").element_handle())
        expect(page.locator("#site-search-input")).to_be_visible()
        if width == 390:
            page.set_viewport_size({"width": 320, "height": 720})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "320px home overflow"
            assert page.locator(".home-search-shortcut").evaluate("(el)=>el.getBoundingClientRect().right<=innerWidth"), "Small-screen search shortcut overflow"
            page.set_viewport_size({"width": width, "height": height})
    else:
        expect(page.locator(".home-search-shortcut")).to_be_hidden()
    expect(page.locator(".whatsapp-fab")).to_be_hidden()
    expect(page.locator(".back-to-top")).to_be_hidden()
    expect(page.locator('.today-actions a[href="iletisim.html"]')).to_be_visible()
    expect(page.locator('.home-footer-actions a[href="#anasayfa"]')).to_have_count(1)
    assert_social_links(".vb-social-links")
    assert page.evaluate("""urls => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)['@graph'].find(x=>x['@type']==='Organization').sameAs.join('|')===urls.join('|')""", social_urls), "Organization social links mismatch"
    assert page.evaluate(r"""() => !performance.getEntriesByType('resource').some(e=>/https:\/\/(www\.)?(youtube|instagram|facebook|tiktok)\.com\//.test(e.name))"""), "Social embeds or tracking requests"
    expect(page.locator(".home-quick-links a")).to_have_count(6)
    expect(page.locator(".v3-daily-grid > section")).to_have_count(2)
    expect(page.locator(".site-footer-v3 a")).to_have_count(30)
    expect(page.locator(".site-footer-v3 a[href=\"gizlilik.html\"]")).to_have_count(1)
    expect(page.locator("#rehberler .topic-card")).to_have_count(10)
    expect(page.locator("#site-nav a[href='visne-cesitleri.html']")).to_have_count(1)
    expect(page.locator('.vb-video-home-link[href="videolar.html"]')).to_be_visible()
    if width == 1440:
        page.set_viewport_size({"width": 1101, "height": 800})
        assert page.locator("#site-nav").evaluate("(el)=>el.getBoundingClientRect().right <= innerWidth + 1"), "Expanded header overflow at 1101px"
        page.set_viewport_size({"width": width, "height": height})
    page.locator(".vb-video-home-link").click()
    expect(page).to_have_url(__import__("re").compile(r"/videolar\.html$"))
    expect(page.locator('#site-nav a[href="videolar.html"]')).to_have_attribute("aria-current", "page")
    cards = page.locator(".video-card[data-video-id]")
    assert cards.count() >= 1
    assert cards.evaluate_all("els=>new Set(els.map(e=>e.dataset.videoId)).size===els.length"), "Duplicate video IDs"
    assert page.locator("[data-video-count]").inner_text() == f"{cards.count()} video"
    assert page.evaluate("""() => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent).mainEntity.numberOfItems === document.querySelectorAll(".video-card[data-video-id]").length"""), "Video structured data count mismatch"
    expect(page.locator(".whatsapp-fab")).to_be_hidden()
    expect(page.locator(".back-to-top")).to_be_hidden()
    expect(page.locator(".vb-footer-top")).to_have_count(1)
    expect(page.locator("#winter-video-title")).to_have_text("Vişne Bahçesinde Kışın Yapmanız Gereken 3 Kontrol")
    expect(page.locator("#kis-bakimi .video-watch")).to_have_attribute("href", "https://www.youtube.com/shorts/DkoWQ3H8mHA")
    for watch in page.locator(".video-watch").all():
        expect(watch).to_have_attribute("rel", "noopener noreferrer")
    video_cover = page.locator(".video-cover img")
    page.wait_for_function("(el)=>el.complete&&el.naturalWidth===360&&el.naturalHeight===640", arg=video_cover.element_handle())
    expect(page.locator("#kis-bakimi .video-related a")).to_have_count(3)
    expect(page.locator("iframe,video,audio")).to_have_count(0)
    assert page.evaluate("() => !performance.getEntriesByType('resource').some(e=>/(youtube|ytimg|googlevideo)\\.com/.test(e.name))"), "Third-party video resource loaded"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Video library overflow"
    if width == 390:
        page.set_viewport_size({"width": 320, "height": 720})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "320px video library overflow"
        page.set_viewport_size({"width": width, "height": height})
    for related in ("budama.html", "gubreleme.html", "haftalik-visne-bakim-programi.html"):
        visit(related)
        expect(page.locator('.vb-related-video[href="videolar.html#kis-bakimi"]')).to_have_count(1)
    visit("iletisim.html")
    assert_social_links(".vb-social-links")
    expect(page.locator("#producer-contact-form")).to_be_visible()
    page.locator(".vb-footer-social").scroll_into_view_if_needed()
    expect(page.locator("body")).to_have_class(__import__("re").compile(r"\bvb-footer-visible\b"))
    expect(page.locator(".back-to-top")).to_be_hidden()
    expect(page.locator(".vb-footer-top")).to_be_visible()
    page.locator(".vb-footer-top").click()
    page.wait_for_function("() => window.scrollY <= 2")
    expect(page.locator("body")).not_to_have_class(__import__("re").compile(r"\bvb-footer-visible\b"))
    if width == 390:
        page.set_viewport_size({"width": 320, "height": 720})
        assert_social_links(".vb-social-links")
        page.set_viewport_size({"width": width, "height": height})
    visit("arastirma-merkezi.html")
    page.locator('[data-search-query="budama"]').click()
    expect(page.locator('[data-search-results] a[href="budama.html"]')).to_be_visible()
    expect(page.locator(".research-category")).to_have_count(10)
    expect(page.locator(".research-category .research-topic")).to_have_count(31)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Research category overflow"
    visit("index.html")
    smart_image = page.locator(".v3-smart-visual img")
    smart_image.scroll_into_view_if_needed()
    page.wait_for_function("(el) => el.complete && el.naturalWidth > 0", arg=smart_image.element_handle())
    expect(page.locator(".guide-grid-four .guide-card-image")).to_have_count(4)
    assert page.locator(".v28-hero-img").evaluate("(el) => el.complete && el.naturalWidth > 0"), "Hero image missing"
    for image in page.locator(".guide-grid-four img").all():
        image.scroll_into_view_if_needed()
        expect(image).to_be_visible()
        page.wait_for_function("(el) => el.complete && el.naturalWidth > 0", arg=image.element_handle())
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Home horizontal overflow"
    visit("visne-cesitleri.html")
    expect(page.locator("[data-variety]")).to_have_count(44)
    page.locator("#variety-search").fill("Menemen")
    expect(page.locator("#variety-count")).to_have_text("11 kayıt")
    page.locator("#variety-search").fill("")
    page.locator("#variety-region").select_option("dwarf")
    expect(page.locator("#variety-count")).to_have_text("12 kayıt")
    page.locator("#variety-search").fill("zzzz-no-match")
    expect(page.locator("#variety-count")).to_have_text("0 kayıt")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Variety catalog horizontal overflow"
    expect(page.locator("#compare-result .compare-card")).to_have_count(2)
    page.locator("#compare-c").select_option("cesit-cupid")
    expect(page.locator("#compare-result .compare-card")).to_have_count(3)
    expect(page.locator("#compare-result")).to_contain_text("Cupid")
    page.locator("#compare-b").select_option("cesit-kutahya")
    expect(page.locator("#compare-result .compare-card")).to_have_count(2)
    page.locator("#compare-c").select_option("")
    expect(page.locator("#compare-status")).to_contain_text("En az iki farklı")
    expect(page.locator("#anaclar")).to_have_count(1)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Comparison horizontal overflow"
    expect(page.locator("[data-variety] th a")).to_have_count(44)
    visit("visne-profil-kutahya.html")
    expect(page.locator("h1")).to_contain_text("Kütahya")
    expect(page.locator("#teknik")).to_have_count(1)
    visit("visne-uretim-bolgeleri.html")
    expect(page.locator("main")).to_contain_text("75.566")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Production guide horizontal overflow"
    visit("visne-ekonomisi.html")
    expect(page.locator("#eco-saleable")).to_have_text("3.600 kg")
    expect(page.locator("#eco-revenue")).to_have_text("180.000 TL")
    expect(page.locator("#eco-cash")).to_have_text("88.000 TL")
    expect(page.locator("#eco-economic")).to_have_text("78.000 TL")
    expect(page.locator("#eco-breakeven")).to_have_text("25,56 TL/kg")
    expect(page.locator("#eco-years tr")).to_have_count(11)
    page.locator("#eco-loss").fill("100")
    page.locator("#eco-form button").click()
    expect(page.locator("#eco-breakeven")).to_have_text("Hesaplanamaz")
    expect(page.locator("#eco-beyield")).to_have_text("Sonlu eşik yok")
    page.locator("#eco-loss").fill("10")
    page.locator("#eco-form button").click()
    expect(page.locator("#eco-cash")).to_have_text("88.000 TL")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Economics page horizontal overflow"
    visit("visne-isleme-ekonomisi.html")
    expect(page.locator("#proc-rows tr")).to_have_count(5)
    expect(page.locator("#proc-row-jam td").nth(1)).to_have_text("122")
    expect(page.locator("#proc-row-jam td").nth(2)).to_have_text("348")
    expect(page.locator("#proc-row-jam td").nth(3)).to_have_text("0,2")
    expect(page.locator("#proc-row-jam td").nth(5)).to_have_text("9.180")
    expect(page.locator("#proc-row-jam td").nth(7)).to_have_text("25.620")
    page.locator("#jam-unsold").fill("100")
    page.locator("#proc-form button").click()
    expect(page.locator("#proc-row-jam td").nth(8)).to_have_text("Hesaplanamaz")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Processing guide horizontal overflow"
    visit("visne-alicilari.html")
    expect(page.locator("[data-buyer]")).to_have_count(7)
    expect(page.locator("#buyer-rows tr")).to_have_count(2)
    expect(page.locator("#buyer-row-a td").nth(4)).to_have_text("132.300")
    expect(page.locator("#buyer-row-a td").nth(5)).to_have_text("44,1")
    expect(page.locator("#buyer-row-b td").nth(4)).to_have_text("127.450")
    page.locator("#buy-a-reject").fill("100")
    page.locator("#buyer-form button").click()
    expect(page.locator("#buyer-row-a td").nth(4)).to_have_text("-4.500")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Buyer guide horizontal overflow"
    visit("dunya-visne-uretimi.html")
    expect(page.locator("[data-world-country]")).to_have_count(10)
    expect(page.locator("[data-world-country]").nth(1)).to_contain_text("Türkiye")
    expect(page.locator("main")).to_contain_text("080921")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "World production page horizontal overflow"
    for guide, fragment, phrase in [("visne-beslenme-saglik.html", "#besin", "50 kcal"), ("visne-isleme-makineleri.html", "#kapasite", "40 kg/saat"), ("visne-mini-tesis.html", "#model", "20 net çalışma günü"), ("visne-tarimsal-destekler.html", "#programlar", "103-5")]:
        visit(guide)
        expect(page.locator(fragment)).to_have_count(1)
        expect(page.locator("main")).to_contain_text(phrase)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), guide + " horizontal overflow"
    visit("budama.html")
    expect(page.locator(".v28-article-figure img")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Article horizontal overflow"
    if width < 800:
        page.locator(".menu-button").click()
        expect(page.locator("#site-nav a[href='arastirma-merkezi.html']")).to_be_visible()
        page.locator(".menu-button").click()
    visit("bilimsel-kaynaklar.html")
    expect(page.locator("[data-source]")).to_have_count(79)
    expect(page.locator("#source-count")).to_have_text("79 kayıt")
    for archived_code in ("K-005", "K-044", "K-047", "K-063"):
        expect(page.locator(f"[data-source]#{archived_code}")).to_have_count(0)
        expect(page.locator(f"#{archived_code}")).to_be_hidden()
    expect(page.locator("main")).not_to_contain_text("WSU Smart Apple Orchard")
    page.locator("#source-search").fill("K-063")
    expect(page.locator("#source-count")).to_have_text("0 kayıt")
    page.locator("#source-search").fill("K-083")
    expect(page.locator("#K-083")).to_be_visible()
    page.locator("#source-search").fill("zzzz-no-match-2027")
    expect(page.locator("#source-count")).to_have_text("0 kayıt")
    visit("haftalik-visne-bakim-programi.html")
    expect(page.locator("[data-week]")).to_have_count(52)
    page.locator("#week-filter").select_option("07")
    assert page.locator("[data-week]:visible").count() > 0
    assert page.locator('[data-week]:visible:not([data-month="07"])').count() == 0
    visit("araclar.html")
    frost = page.locator('form[data-v21="frost"]')
    frost.locator('[name="n"]').fill("100")
    frost.locator('[name="d"]').fill("25")
    frost.locator('button[type="submit"]').click()
    expect(frost.locator("output")).to_contain_text("25 %")
    frost.locator('[name="d"]').fill("101")
    frost.locator('button[type="submit"]').click()
    expect(frost.locator("output")).to_contain_text("aşamaz")
    expect(page.locator('form[data-v21="jam"] output')).to_contain_text("348")
    expect(page.locator('form[data-v21="profit"] output')).to_contain_text("70.000")
    visit("akilli-bahce.html")
    expect(page.locator("#tm-status")).to_contain_text("DEMO")
    expect(page.locator(".tm-card")).to_have_count(13)
    expect(page.locator("#tm-chart svg")).to_have_count(1)
    assert page.locator(".tm-controls").evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2"), "Telemetry control overflow"
    visit("bahcem.html")
    expect(page.locator("#bc-state")).to_contain_text("kapalı")
    assert page.locator("#bp-view").evaluate("(el)=>!!(el.compareDocumentPosition(document.querySelector(\".v3-integrations\")) & Node.DOCUMENT_POSITION_FOLLOWING)")
    expect(page.locator(".v3-integrations")).not_to_have_attribute("open", "")
    page.locator(".v3-integrations summary").click()
    expect(page.locator("#bc-state")).to_be_visible()
    page.locator(".v3-integrations summary").click()
    expect(page.locator("#bs-state")).to_contain_text("kapalı")
    expect(page.locator("#tm-refresh")).to_be_disabled()
    expect(page.locator("#bp-view form")).to_have_count(1)
    page.locator('#bp-view input[name="code"]').fill("TEST-01")
    page.locator('#bp-view input[name="block"]').fill("Test")
    page.locator('#bp-view button[type="submit"]').click()
    expect(page.locator("#bp-view tbody")).to_contain_text("TEST-01")
    page.reload(wait_until="load")
    expect(page.locator("#bp-view tbody")).to_contain_text("TEST-01")
    page.locator('[data-bp-tab="tasks"]').click()
    expect(page.locator("#bp-view tbody tr")).to_have_count(52)
    page.locator('[data-bp-tab="stock"]').click()
    page.locator('#bp-view input[name="code"]').fill("TEST-STOK")
    page.locator('#bp-view input[name="name"]').fill("Test ürün")
    page.locator('#bp-view input[name="open"]').fill("10")
    page.locator('#bp-view button[type="submit"]').click()
    expect(page.locator("#bp-view tbody").first).to_contain_text("TEST-STOK")
    page.locator('[data-bp-tab="ledger"]').click()
    page.locator('#bp-view input[name="date"]').fill("2027-07-01")
    page.locator('#bp-view select[name="type"]').select_option("Satış")
    page.locator('#bp-view input[name="qty"]').fill("100")
    page.locator('#bp-view select[name="unit"]').select_option("kg")
    page.locator('#bp-view input[name="price"]').fill("30")
    page.locator('#bp-view input[name="paid"]').fill("2000")
    page.locator('#bp-view textarea[name="note"]').fill("Test satış")
    page.locator('#bp-view button[type="submit"]').click()
    expect(page.locator("#bp-metrics")).to_contain_text("3.000 TL")
    page.locator('[data-bp-tab="reports"]').click()
    with page.expect_download() as download:
        page.get_by_role("button", name="Panel yedeği (JSON)").click()
    assert download.value.suggested_filename.endswith(".json")
    visit("index.html")
    protected = page.evaluate("!document.body.dispatchEvent(new Event('copy',{bubbles:true,cancelable:true}))")
    assert protected, "Public copy protection missing"
    visit("araclar.html")
    allowed = page.locator('form[data-v21="frost"] input[name="n"]').evaluate("(el)=>el.dispatchEvent(new Event('paste',{bubbles:true,cancelable:true}))")
    assert allowed, "Input paste blocked"
    if width < 800:
        visit("index.html")
        page.locator(".menu-button").click()
        expect(page.locator("#site-nav")).to_have_class(__import__("re").compile(r"\bopen\b"))
    assert not errors, errors
    context.close()
    print("Browser smoke PASS", width, height)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for dims in ((1440,900),(768,1024),(390,844)):
            run(browser,*dims)
        browser.close()
finally:
    server.shutdown()


