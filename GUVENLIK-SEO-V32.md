# V3.2 güvenlik ve SEO

- Yayın paketine sayfa başına CSP eklenir, inline script hash ile izinli; inline olaylar yasak. Stillerde uyumluluk için unsafe-inline, HTTPS görsellerine izin mevcut. Haricî font ve hava API'si açık; kapalı bulut entegrasyonları açılmadan CSP tekrar incelenmeli.
- Meta CSP, HTTP frame-ancestors, HSTS, nosniff veya X-Frame-Options sağlamaz. Bu başlıklar ve WAF için onaylı proxy/hosting veya hesap ayarı gerekir. DNS değişikliği yapılmadı.
- GitHub Pages Enforce HTTPS, GitHub 2FA, dal koruma/required checks ve domain verification hesap sahibinin yetkili ayarlarıdır. Güvenlik testleri tam sızma testi değildir.
- 79 URL; mevcut 78 URL korunur. Gizlilik sayfası teknik bilgilendirme, site sahibinin nihai KVKK metni ve veri sorumlusu doğrulaması gereklidir.
- Search Console alan adı sahipliği DNS TXT doğrulaması, sitemap gönderme ve indeks raporu; Bing doğrulaması; GA4 ölçüm kimliği ve hukuki değerlendirme gerekir. İzleme kodu veya DNS kaydı uydurulmaz. Canlı performans için PageSpeed Insights: https://pagespeed.web.dev/ ; saha verisi bulunmuyorsa INP/LCP/CLS puanı uydurulmaz.
- Canlı denetim raporu Pages dağıtımından sonra alınır. Ağ ve sertifika doğrulaması, HTTP->HTTPS, beş URL, başlıklar ve sitemap sayısı. Eksik başlıklar ayrıca ele alınmalı. Yerel tarayıcı testleri gerçek Core Web Vitals saha verisi değildir.
