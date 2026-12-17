# V3.2 güvenlik ve SEO

- Yayın paketine sayfa başına CSP eklenir, inline script hash ile izinli; inline olaylar yasak. Stillerde uyumluluk için unsafe-inline, HTTPS görsellerine izin mevcut. Haricî font ve hava API'si açık; kapalı bulut entegrasyonları açılmadan CSP tekrar incelenmeli.
- Meta CSP, HTTP frame-ancestors, HSTS, nosniff veya X-Frame-Options sağlamaz. Bu başlıklar ve WAF için onaylı proxy/hosting veya hesap ayarı gerekir. DNS değişikliği yapılmadı.
- GitHub Pages Enforce HTTPS, GitHub 2FA, dal koruma/required checks ve domain verification hesap sahibinin yetkili ayarlarıdır. Güvenlik testleri tam sızma testi değildir.
- 79 URL; mevcut 78 URL korunur. Gizlilik sayfası teknik bilgilendirme, site sahibinin nihai KVKK metni ve veri sorumlusu doğrulaması gereklidir.
- Search Console alan adı sahipliği DNS TXT doğrulaması, sitemap gönderme ve indeks raporu; Bing doğrulaması; GA4 ölçüm kimliği ve hukuki değerlendirme gerekir. İzleme kodu veya DNS kaydı uydurulmaz. Canlı performans için PageSpeed Insights: https://pagespeed.web.dev/ ; saha verisi bulunmuyorsa INP/LCP/CLS puanı uydurulmaz.
- Canlı denetim raporu Pages dağıtımından sonra alınır. Ağ ve sertifika doğrulaması, HTTP->HTTPS, beş URL, başlıklar ve sitemap sayısı. Eksik başlıklar ayrıca ele alınmalı. Yerel tarayıcı testleri gerçek Core Web Vitals saha verisi değildir.

## 17 Aralık 2026 canlı kontrolü ve yönetim adımları

Pages #155 dağıtımı başarılı, canlı HTTPS beş URL'de 200, sitemap 79 URL ve meta CSP mevcut. HTTP adresi HTTPS'e yönlenmedi; canlı denetimin çıkış kodu 1 önceki continue-on-error nedeniyle genel iş akışında görünür bir başarısızlık oluşturmamıştı. Bu maskeleme kaldırıldı. Eksik HTTP başlıkları: HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy. Başlık eksikleri uyarı; HTTPS ve erişim hataları başarısızlık olarak raporlanır. Başarılı dağıtım, canlı denetimin başarı garantisi değildir.

DNS: dört GitHub Pages A kaydı, www CNAME kök alan adı, NS nova.dns-parking.com ve cosmos.dns-parking.com. Eski sabit aurora sunucu sorgusu kaldırıldı; güncel yetkili NS ve DS kaydı kontrol edilecek. DNS değişmedi. GitHub Settings > Pages > Enforce HTTPS önceliklidir. Cloudflare geçişi yalnız hesap sahibi erişimi, tam DNS yedeği, mevcut e-posta/TXT/MX kayıtlarının korunması ve geçerli origin sertifikası doğrulandıktan sonra değerlendirilir. Flexible SSL kullanılmaz. DNSSEC geçişi mevcut DS kaydı ve yeni sağlayıcının talimatı kontrol edilerek yapılır. Search Console için alan adı mülkü, Google tarafından verilen gerçek TXT kaydı ve sitemap gönderimi gerekir. Manuel Canlı HTTPS ve SEO denetimi iş akışı siteyi yeniden dağıtmadan test yapar.
