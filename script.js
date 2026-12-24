const menuButton=document.querySelector('.menu-button');const navigation=document.querySelector('#site-nav');
if(navigation&&!navigation.querySelector('a[href="bahcem.html"]')){const orchardLink=document.createElement('a');orchardLink.href='bahcem.html';orchardLink.textContent='Bahçem';const contactLink=navigation.querySelector('a[href="iletisim.html"]');navigation.insertBefore(orchardLink,contactLink||null)}
if(navigation&&!navigation.querySelector('a[href="arastirma-merkezi.html"]')){const researchLink=document.createElement('a');researchLink.href='arastirma-merkezi.html';researchLink.textContent='Araştırma';const calendar=navigation.querySelector('a[href="takvim.html"]');navigation.insertBefore(researchLink,calendar||null)}
if(navigation&&!navigation.querySelector('a[href="videolar.html"]')){const videoLink=document.createElement('a');videoLink.href='videolar.html';videoLink.textContent='Videolar';navigation.insertBefore(videoLink,navigation.querySelector('a[href="iletisim.html"]')||null)}
if(navigation){const guides=navigation.querySelector('a[href="/#rehberler"]');if(guides){guides.textContent='Konular';if(!navigation.querySelector('a[href="visne-cesitleri.html"]')){const a=document.createElement('a');a.href='visne-cesitleri.html';a.textContent='Çeşitler';guides.after(a)}}for(const a of navigation.querySelectorAll('a')){const url=new URL(a.href,location.href);if(url.pathname===location.pathname&&!url.hash)a.setAttribute('aria-current','page')}}
if(menuButton&&navigation){menuButton.addEventListener('click',()=>{const open=menuButton.getAttribute('aria-expanded')==='true';menuButton.setAttribute('aria-expanded',String(!open));navigation.classList.toggle('open',!open)});navigation.querySelectorAll('a').forEach(link=>link.addEventListener('click',()=>{navigation.classList.remove('open');menuButton.setAttribute('aria-expanded','false')}))}
const homeSearchShortcut=document.querySelector('.home-search-shortcut');
if(homeSearchShortcut&&menuButton&&navigation)homeSearchShortcut.addEventListener('click',()=>{navigation.classList.remove('open');menuButton.setAttribute('aria-expanded','false')});
const year=document.querySelector('#year');if(year)year.textContent=new Date().getFullYear();
// The orchard is in Türkiye; the calendar date should not depend on the visitor's timezone.
const orchardDate=document.querySelector('#today-local-date');
if(orchardDate){
  const now=new Date(),zone='Europe/Istanbul';
  const dateParts=Object.fromEntries(new Intl.DateTimeFormat('en-GB',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).map(part=>[part.type,part.value]));
  orchardDate.dateTime=dateParts.year+'-'+dateParts.month+'-'+dateParts.day;
  orchardDate.textContent=new Intl.DateTimeFormat('tr-TR',{timeZone:zone,day:'numeric',month:'long',weekday:'long'}).format(now);
}


const monthData=[['Ocak','Don, kar yükü ve kırık dalları kontrol edin.'],['Şubat','Budama planını don riskine göre hazırlayın.'],['Mart','Tomurcuk gelişimi ve drenajı izleyin.'],['Nisan','Çiçeklenme, geç don ve arı faaliyetini takip edin.'],['Mayıs','Meyve tutumu, sürgün ve yaprakları kaydedin.'],['Haziran','Su stresi, meyve gelişimi ve zararlı riskini izleyin.'],['Temmuz','Olgunluk, hasat ve hızlı gölgelemeyi planlayın.'],['Ağustos','Hasat sonrası ağaç sağlığını kontrol edin.'],['Eylül','Toprak-yaprak analizi ve sonbahar bakımını planlayın.'],['Ekim','Yaprak dökümü, hijyen ve organik madde planını yapın.'],['Kasım','Drenajı, fidan ihtiyacını ve hastalıklı materyali yönetin.'],['Aralık','Sezon kayıtlarını, ekipmanı ve yeni yıl bütçesini gözden geçirin.']];
const monthIndex=Number(new Intl.DateTimeFormat('en-US',{month:'numeric',timeZone:'Europe/Istanbul'}).format(new Date()))-1,monthLabel=document.querySelector('#current-month-label'),monthTask=document.querySelector('#current-month-task');if(monthLabel)monthLabel.textContent=`${monthData[monthIndex][0]} ayında bahçede`;if(monthTask)monthTask.textContent=monthData[monthIndex][1];

const stages={dinlenme:{title:'Dinlenme dönemi',text:'Ağaç yapraksızken taç yapısı, kuru dallar, gövde yaraları ve bahçenin drenajı daha kolay görülür.',tasks:['Geçmiş sezon kayıtlarını karşılaştırın','Budama aletlerini temizleyip bileyin','Toprak analizini ve girdi planını tamamlayın'],warning:'Don riski yüksekken acele budama yapmayın; her ağaca aynı şiddeti uygulamayın.'},tomurcuk:{title:'Tomurcuk kabarması',text:'Takvim tarihinden çok tomurcuğun gerçek gelişimi önemlidir. Bahçenin farklı noktaları aynı hızda ilerlemeyebilir.',tasks:['Temsilî ağaçlarda dönemi kaydedin','Yağış ve sıcaklık tahminini izleyin','Önceki yıl hastalık görülen noktaları kontrol edin'],warning:'Fenolojiyi görmeden rutin uygulama başlatmayın.'},cicek:{title:'Çiçeklenme',text:'Geç don, yağış, rüzgâr ve arı hareketi meyve tutumunu birlikte etkiler.',tasks:['Alçak ve kapalı noktaları ayrıca izleyin','Çiçek başlangıcı ve tam çiçek tarihini yazın','Arı faaliyetini günün farklı saatlerinde gözleyin'],warning:'Arıların aktif olduğu saatlerde riskli uygulamalardan kaçının; etiketi esas alın.'},meyve:{title:'Meyve gelişimi',text:'Ürün yükü, sürgün gelişimi ve kök bölgesi nemi birlikte okunmalıdır.',tasks:['Damlatıcı debilerini karşılaştırın','Meyve ve sürgün gelişimini haftalık kaydedin','Yaprak altı ve meyvelerde belirti arayın'],warning:'Yalnızca yüzey nemine bakarak sulama kararı vermeyin.'},hasat:{title:'Hasat sonrası',text:'Yapraklar yeni sezon için depo oluşturmaya devam eder; bakım hasatla bitmez.',tasks:['Kırık dal ve erken yaprak dökümünü işaretleyin','Verim ve ıskarta miktarını kaydedin','Sulamayı bir anda kesmeden ihtiyaca göre azaltın'],warning:'Hasat bitti diye ağacı susuz bırakmayın veya gereksiz azot vermeyin.'}};
const stagePanel=document.querySelector('#stage-panel');function showStage(key){const item=stages[key];if(!stagePanel||!item)return;stagePanel.innerHTML=`<div><h3>${item.title}</h3><p>${item.text}</p><ul>${item.tasks.map(task=>`<li>${task}</li>`).join('')}</ul></div><div class="stage-warning"><strong>Bu dönemde sık hata</strong>${item.warning}</div>`}document.querySelectorAll('[data-stage]').forEach(button=>button.addEventListener('click',()=>{document.querySelectorAll('[data-stage]').forEach(item=>item.classList.remove('active'));button.classList.add('active');showStage(button.dataset.stage)}));showStage('dinlenme');

const mixForm=document.querySelector('#mix-form');if(mixForm)mixForm.addEventListener('submit',event=>{event.preventDefault();const tank=Number(document.querySelector('#tank-volume').value),dose=Number(document.querySelector('#label-dose').value),unit=document.querySelector('#dose-unit').value,result=document.querySelector('#mix-result');const total=tank*dose/100;result.textContent=`${tank.toLocaleString('tr-TR')} L su için: ${total.toLocaleString('tr-TR',{maximumFractionDigits:2})} ${unit}`});

const storageKey='visneBahcesiKayitlari';const recordForm=document.querySelector('#record-form'),recordList=document.querySelector('#record-list'),recordDate=document.querySelector('#record-date');if(recordDate)recordDate.value=new Date().toISOString().slice(0,10);function getRecords(){try{const data=JSON.parse(localStorage.getItem(storageKey)||'[]');return Array.isArray(data)?data.filter(r=>r&&typeof r==='object'):[]}catch{return[]}}function esc(value){return String(value).replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]))}function renderRecords(){if(!recordList)return;const records=getRecords();recordList.innerHTML=records.length?records.slice(0,4).map((r,i)=>`<div class="record-item"><strong>${new Date(`${r.date}T12:00:00`).toLocaleDateString('tr-TR')}</strong><span>${esc(r.type)}: ${esc(r.note)}</span><button type="button" data-delete="${i}" aria-label="Kaydı sil">×</button></div>`).join(''):'<p class="record-empty">Henüz kayıt yok. İlk bahçe notunuzu ekleyin.</p>'}if(recordForm)recordForm.addEventListener('submit',event=>{event.preventDefault();const records=getRecords();records.unshift({date:recordDate.value,type:document.querySelector('#record-type').value,note:document.querySelector('#record-note').value.trim()});localStorage.setItem(storageKey,JSON.stringify(records.slice(0,20)));recordForm.reset();recordDate.value=new Date().toISOString().slice(0,10);renderRecords()});if(recordList)recordList.addEventListener('click',event=>{const button=event.target.closest('[data-delete]');if(!button)return;const records=getRecords();records.splice(Number(button.dataset.delete),1);localStorage.setItem(storageKey,JSON.stringify(records));renderRecords()});renderRecords();

if(!document.querySelector('link[href="contact.css"]')){const contactStyles=document.createElement('link');contactStyles.rel='stylesheet';contactStyles.href='contact.css';document.head.appendChild(contactStyles)}
if(!document.querySelector('#producer-contact-form')){const whatsapp=document.createElement('a');whatsapp.className='whatsapp-fab';whatsapp.href='iletisim.html';whatsapp.setAttribute('aria-label','WhatsApp üzerinden iletişim kur');whatsapp.innerHTML='<b aria-hidden="true">●</b><span>Bahçenizi sorun</span>';document.body.appendChild(whatsapp)}
const articleBody=document.querySelector('.article-body');if(articleBody){const title=document.querySelector('h1')?.textContent.trim()||document.title;const feedback=document.createElement('aside');feedback.className='guide-feedback';feedback.innerHTML=`<strong>Bu rehber işinize yaradı mı?</strong><p>Kısa geri bildiriminiz, sonraki içerikleri gerçek üretici ihtiyaçlarına göre geliştirmemize yardım eder.</p><div class="feedback-actions"><a href="https://wa.me/905413350929?text=${encodeURIComponent(`Merhaba, “${title}” rehberi işime yaradı.`)}" target="_blank" rel="noopener">Evet, yararlı oldu</a><a href="https://wa.me/905413350929?text=${encodeURIComponent(`Merhaba, “${title}” rehberinde şu bilgi eksik kaldı: `)}" target="_blank" rel="noopener">Eksik bilgi bildir</a><a href="iletisim.html">Bahçemle ilgili soru sor</a></div>`;articleBody.appendChild(feedback)}

const siteFooter=document.querySelector('footer');if(siteFooter&&!siteFooter.querySelector('.image-credits')){const credits=document.createElement('small');credits.className='image-credits';credits.innerHTML='Fotoğraflar yalnızca <i>Prunus cerasus</i> (vişne) olarak doğrulanan kayıtlardan seçildi: <a href="https://commons.wikimedia.org/wiki/File:EvansCherriesRipening.jpg" target="_blank" rel="noopener">Montanabw</a>, <a href="https://commons.wikimedia.org/wiki/File:Visin_pe_rod.jpg" target="_blank" rel="noopener">Miehs</a> ve <a href="https://commons.wikimedia.org/wiki/File:Vi%C5%A1e%C5%88.jpg" target="_blank" rel="noopener">Prazak</a> / Wikimedia Commons.';siteFooter.appendChild(credits)}


const todayPlans={
 dinlenme:{title:'Kış dinlenmesi',tasks:['Kuru, kırık ve hastalıklı dalları işaretleyin.','Drenajı ve kış zararını kontrol edin.','Toprak analizi ile yeni sezon girdilerini planlayın.'],irrigation:'Toprak nemliyse rutin sulama yapmayın; uzun kurak dönemde kök derinliğini kontrol edin.',protection:'Mumya meyve, kanserli doku ve budama hijyenine odaklanın.'},
 kabarma:{title:'Tomurcuk kabarması',tasks:['Erken ve geç uyanan bahçe bölümlerini kaydedin.','Gece en düşük sıcaklığı bahçe içinde ölçün.','Dallar üzerinde yumurta ve kabuklu zararlı kontrolü yapın.'],irrigation:'20–30 cm kök derinliğini kontrol edin; soğuk toprağı gereksiz suyla doyurmayın.',protection:'Monilya geçmişi ile yaklaşan serin ve yağışlı havayı birlikte değerlendirin.'},
 tomurcuk:{title:'Beyaz tomurcuk',tasks:['Çiçek açma oranını temsilî ağaçlarda karşılaştırın.','Don ve yağış tahminini günlük izleyin.','Arı hareketi başlamadan önce riskli işleri tamamlayın.'],irrigation:'Su stresini önleyin ancak kök bölgesinde havasızlık oluşturmayın.',protection:'Çiçek hastalığı riskinde fenoloji, yağış ve bahçe geçmişini birlikte okuyun.'},
 cicek:{title:'Tam çiçeklenme',tasks:['Alçak bölgelerde don zararını ayrıca inceleyin.','Arı hareketini sabah ve öğlen kaydedin.','Kahverengileşen çiçek demetlerini işaretleyin.'],irrigation:'Kök nemini dengeli tutun; ağır topraklı bölümü aynı süreyle sulamayın.',protection:'Arıların aktif olduğu saatlerde riskli uygulama yapmayın; ürün etiketini esas alın.'},
 tutum:{title:'Meyve tutumu',tasks:['Gerçek meyve tutumunu farklı taç yönlerinde kontrol edin.','Genç sürgünlerde yaprak biti ve kıvrılma arayın.','İlk yaprak lekelerini ve dağılımını kaydedin.'],irrigation:'Damlatıcı başı, ortası ve sonunda gerçek debiyi karşılaştırın.',protection:'Yaprak lekesi, yaprak biti ve faydalı böcekleri birlikte gözleyin.'},
 irilesme:{title:'Meyve irileşmesi',tasks:['Meyve çapı ve sürgün gelişimini haftalık karşılaştırın.','Kiraz sineği tuzaklarını aynı günlerde okuyun.','Sulama hacmini sayaçtan kaydedin.'],irrigation:'Sıcaklık, rüzgâr, toprak ve ürün yüküne göre süreyi ayarlayın.',protection:'Tuzak sayımı tek başına ilaçlama değildir; resmî eşik ve yerel uyarıyı kontrol edin.'},
 renklenme:{title:'Renklenme ve hasat önü',tasks:['Farklı sıralarda renk ve olgunluğu karşılaştırın.','Çatlama, çürüme ve zararlı belirtisini kaydedin.','Son uygulama ve hasat aralığını doğrulayın.'],irrigation:'Ani kurutma–aşırı sulama döngüsünden kaçının; yağışı hesaba katın.',protection:'Kalıntı ve hasat öncesi bekleme süresi kontrol edilmeden uygulama yapmayın.'},
 hasat:{title:'Hasat',tasks:['Serin saatlerde toplama ve hızlı gölgeleme planlayın.','Kasa, kilogram ve ıskarta miktarını ayrı kaydedin.','Çürük ve zarar görmüş meyveyi ayırın.'],irrigation:'Hasat güvenliğini bozacak sulamadan kaçının; sonrasında suyu bir anda kesmeyin.',protection:'Hasat aralığı dolmamış hiçbir parselde toplama yapmayın.'},
 'hasat-sonrasi':{title:'Hasat sonrası',tasks:['Erken yaprak dökümü ve yaprak lekesini izleyin.','Yaprak analizi için temsilî örnekleme planlayın.','Verim, maliyet ve ıskarta kayıtlarını karşılaştırın.'],irrigation:'Sağlıklı yaprakları koruyun; serinleme ve yağışla sulamayı kademeli azaltın.',protection:'Kırık dal, zamklanma ve sezon boyunca görülen sorunları haritada işaretleyin.'}
};
let latestWeatherData=null;
function defaultTodayStage(){return ['dinlenme','dinlenme','kabarma','tomurcuk','tutum','irilesme','renklenme','hasat','hasat-sonrasi','hasat-sonrasi','dinlenme','dinlenme'][new Date().getMonth()]}
function renderTodayPlanner(){
 const select=document.querySelector('#today-stage'),list=document.querySelector('#today-task-list');if(!select||!list)return;
 const plan=todayPlans[select.value]||todayPlans[defaultTodayStage()];document.querySelector('#today-stage-title').textContent=plan.title;list.innerHTML=plan.tasks.map(task=>'<li>'+task+'</li>').join('');
 const irrigation=document.querySelector('#today-irrigation'),protection=document.querySelector('#today-protection'),line=document.querySelector('#current-month-task');let irrigationText=plan.irrigation,protectionText=plan.protection,weatherText=monthData[new Date().getMonth()][1],alert=false;
 if(latestWeatherData){const d=latestWeatherData.daily,c=latestWeatherData.current,min=Math.min(...d.temperature_2m_min.slice(0,3)),rain=Math.max(...d.precipitation_probability_max.slice(0,3).map(Number)),wind=Math.max(...d.wind_speed_10m_max.slice(0,3));const signals=[];if(min<=2){signals.push('3 gün içinde '+Math.round(min)+'°C: don takibini sıklaştırın');protectionText='Don riski: alçak bölümlerde bahçe içi sıcaklığı ayrıca ölçün.';alert=true}if(rain>=50){signals.push('yağış olasılığı %'+Math.round(rain));irrigationText='Yağış ihtimali var; sulamadan önce kök nemini yeniden kontrol edin.';alert=true}if(wind>=20){signals.push('rüzgâr '+Math.round(wind)+' km/sa');protectionText='Kuvvetli rüzgâr ihtimali: ilaç sürüklenmesi riskine dikkat edin.';alert=true}if(!signals.length)signals.push(Math.round(c.temperature_2m)+'°C, yakın tahminde belirgin don/yağış/kuvvetli rüzgâr sinyali yok');weatherText=signals.join(' · ')}
 irrigation.textContent=irrigationText;protection.textContent=protectionText;irrigation.className=alert?'today-alert':'today-good';protection.className=alert?'today-alert':'today-good';if(line)line.textContent=weatherText;
}
const todayStage=document.querySelector('#today-stage');if(todayStage){const saved=localStorage.getItem('visneFenolojiDonemi');todayStage.value=todayPlans[saved]?saved:defaultTodayStage();todayStage.addEventListener('change',()=>{localStorage.setItem('visneFenolojiDonemi',todayStage.value);renderTodayPlanner()});renderTodayPlanner()}

const weatherEls={loading:document.querySelector('#weather-loading'),content:document.querySelector('#weather-content'),updated:document.querySelector('#weather-updated'),icon:document.querySelector('#weather-icon'),temp:document.querySelector('#weather-temp'),condition:document.querySelector('#weather-condition'),feels:document.querySelector('#weather-feels'),humidity:document.querySelector('#weather-humidity'),wind:document.querySelector('#weather-wind'),rain:document.querySelector('#weather-rain'),forecast:document.querySelector('#weather-forecast'),advice:document.querySelector('#weather-advice'),refresh:document.querySelector('#weather-refresh')};
const weatherCodes={0:['Açık','☀️'],1:['Çoğunlukla açık','🌤️'],2:['Parçalı bulutlu','⛅'],3:['Kapalı','☁️'],45:['Sisli','🌫️'],48:['Kırağılı sis','🌫️'],51:['Hafif çisenti','🌦️'],53:['Çisenti','🌦️'],55:['Kuvvetli çisenti','🌧️'],56:['Donan çisenti','🌨️'],57:['Kuvvetli donan çisenti','🌨️'],61:['Hafif yağmur','🌦️'],63:['Yağmurlu','🌧️'],65:['Kuvvetli yağmur','🌧️'],66:['Donan yağmur','🌨️'],67:['Kuvvetli donan yağmur','🌨️'],71:['Hafif kar','🌨️'],73:['Karlı','🌨️'],75:['Kuvvetli kar','❄️'],77:['Kar taneleri','❄️'],80:['Hafif sağanak','🌦️'],81:['Sağanak','🌧️'],82:['Kuvvetli sağanak','⛈️'],85:['Kar sağanağı','🌨️'],86:['Kuvvetli kar sağanağı','❄️'],95:['Gök gürültülü','⛈️'],96:['Dolu riskli fırtına','⛈️'],99:['Kuvvetli dolu riski','⛈️']};
function weatherLabel(code){return weatherCodes[code]||['Değişken','🌤️']}
async function loadYesilkoyWeather(){
 if(!weatherEls.loading)return;
 weatherEls.refresh.disabled=true;weatherEls.loading.hidden=false;weatherEls.loading.className='weather-loading';weatherEls.loading.textContent='Yeşilköy tahmini yükleniyor…';weatherEls.content.hidden=true;weatherEls.advice.hidden=true;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),10000);
 try{
  const url='https://api.open-meteo.com/v1/forecast?latitude=37.1826548&longitude=29.8127360&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max&timezone=Europe%2FIstanbul&forecast_days=4';
  const response=await fetch(url,{signal:controller.signal});if(!response.ok)throw new Error('weather');
  const data=await response.json(),current=data.current,daily=data.daily,[label,icon]=weatherLabel(current.weather_code);latestWeatherData=data;renderTodayPlanner();
  weatherEls.icon.textContent=icon;weatherEls.temp.textContent=Math.round(current.temperature_2m);weatherEls.condition.textContent=label;weatherEls.feels.textContent=Math.round(current.apparent_temperature);weatherEls.humidity.textContent=Math.round(current.relative_humidity_2m);weatherEls.wind.textContent=Math.round(current.wind_speed_10m);weatherEls.rain.textContent=Number(current.precipitation).toLocaleString('tr-TR',{maximumFractionDigits:1});
  weatherEls.forecast.innerHTML=daily.time.map((date,index)=>{const [dayLabel,dayIcon]=weatherLabel(daily.weather_code[index]);const day=index===0?'Bugün':new Date(date+'T12:00:00').toLocaleDateString('tr-TR',{weekday:'short'});return '<article class="forecast-day" title="'+dayLabel+'"><span aria-hidden="true">'+dayIcon+'</span><strong>'+day+'</strong><small>'+Math.round(daily.temperature_2m_min[index])+'° / '+Math.round(daily.temperature_2m_max[index])+'° · yağış %'+Math.round(daily.precipitation_probability_max[index]||0)+'</small></article>'}).join('');
  const minTemp=Math.min(...daily.temperature_2m_min.slice(0,3)),maxWind=Math.max(...daily.wind_speed_10m_max.slice(0,3)),maxRain=Math.max(...daily.precipitation_probability_max.slice(0,3).map(Number)),rainSum=daily.precipitation_sum.slice(0,3).reduce((a,b)=>a+Number(b||0),0);const notices=[];
  if(minTemp<=2)notices.push('Önümüzdeki 3 günde '+Math.round(minTemp)+'°C bekleniyor; bahçenin alçak kesimlerinde don riskini ayrıca izleyin.');
  if(maxRain>=50||rainSum>=2)notices.push('Yağış ihtimali var; ilaçlama zamanını ve sulama ihtiyacını yeniden değerlendirin.');
  if(maxWind>=20)notices.push('Rüzgâr '+Math.round(maxWind)+' km/sa düzeyine çıkabilir; ilaç sürüklenmesi riskine dikkat edin.');
  weatherEls.advice.className='weather-advice'+(notices.length?'':' good');weatherEls.advice.innerHTML='<strong>'+(notices.length?'Bahçe işi uyarısı':'Bahçe için sakin görünüm')+'</strong>'+(notices.length?notices.join(' '):'Yakın tahminde belirgin don, yağış veya kuvvetli rüzgâr sinyali yok. Yine de bahçe içi ölçümü esas alın.');weatherEls.advice.hidden=false;
  weatherEls.updated.textContent=new Date().toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'});weatherEls.loading.hidden=true;weatherEls.content.hidden=false;
 }catch(error){weatherEls.loading.className='weather-error';weatherEls.loading.innerHTML='<strong>Hava durumu şu anda alınamadı.</strong><br>İnternet bağlantınızı kontrol edip yeniden deneyin.';weatherEls.updated.textContent='alınamadı'}finally{clearTimeout(timer);weatherEls.refresh.disabled=false}
}
if(weatherEls.refresh){weatherEls.refresh.addEventListener('click',loadYesilkoyWeather);loadYesilkoyWeather()}


// Ortak erişilebilirlik ve uzun sayfa yardımcıları
const mainContent=document.querySelector('main');
if(mainContent){
  if(!mainContent.id) mainContent.id='ana-icerik';
  if(!document.querySelector('.skip-link')){
    const skipLink=document.createElement('a');
    skipLink.className='skip-link';
    skipLink.href='#'+mainContent.id;
    skipLink.textContent='Ana içeriğe geç';
    document.body.prepend(skipLink);
  }
}
if(navigation){
  const currentFile=location.pathname.split('/').pop()||'index.html';
  navigation.querySelectorAll('a[href]').forEach(link=>{
    const linkFile=link.getAttribute('href').split('#')[0];
    if(linkFile&&linkFile===currentFile)link.setAttribute('aria-current','page');
  });
}
if(menuButton&&navigation){
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'&&navigation.classList.contains('open')){
      navigation.classList.remove('open');
      menuButton.setAttribute('aria-expanded','false');
      menuButton.focus();
    }
  });
}
if(!document.querySelector('.back-to-top')){
  const backToTop=document.createElement('button');
  backToTop.className='back-to-top';
  backToTop.type='button';
  backToTop.setAttribute('aria-label','Sayfanın başına dön');
  backToTop.textContent='↑';
  document.body.appendChild(backToTop);
  const updateBackToTop=()=>backToTop.classList.toggle('visible',window.scrollY>700);
  window.addEventListener('scroll',updateBackToTop,{passive:true});
  updateBackToTop();
  backToTop.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));
}

// Content protection: deterrent only; keep forms, navigation and keyboard access usable.
(()=>{
  const editableSelector='input, textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"], [data-copy-allowed]';
  const editable=node=>!!(node&&(node.nodeType===1?node:node.parentElement)?.closest(editableSelector));
  const allowed=e=>editable(e.target)||((e.type==='copy'||e.type==='cut'||e.type==='paste'||e.type==='keydown')&&editable(document.activeElement));
  const stop=e=>{if(!allowed(e))e.preventDefault()};
  for(const type of ['copy','cut','paste','selectstart','contextmenu'])document.addEventListener(type,stop,true);
  document.addEventListener('dragstart',e=>{if(!allowed(e))e.preventDefault()},true);
  document.addEventListener('keydown',e=>{
    if(allowed(e)||!(e.ctrlKey||e.metaKey)||e.altKey)return;
    if(['a','c','x','v'].includes(e.key.toLowerCase()))e.preventDefault();
  },true);
})();

// V3.0: shared footer navigation; no network requests or personal data access.
(()=>{const footer=document.querySelector("footer");if(!footer||footer.querySelector(".site-footer-v3"))return;
const groups=[["Vişne ve yetiştiricilik",[["Çeşit ansiklopedisi","visne-cesitleri.html"],["Anaçlar","visne-cesitleri.html#anaclar"],["Vişne yetiştiriciliği","yetistiricilik.html"],["Budama","budama.html"],["Gübreleme","gubreleme.html"],["Bitki sağlığı","hastaliklar.html"],["Sulama","visne-sulama-rehberi.html"]]],["Hasat ve işleme",[["Hasat zamanı","visne-hasat-zamani.html"],["Vişne ürünleri","visneden-yapilabilecek-urunler.html"],["İşleme ekonomisi","visne-isleme-ekonomisi.html"],["İşleme makineleri","visne-isleme-makineleri.html"],["Küçük tesis","visne-mini-tesis.html"],["Beslenme ve sağlık","visne-beslenme-saglik.html"]]],["Ekonomi ve destekler",[["Bahçe ekonomisi","visne-ekonomisi.html"],["Alıcılar ve pazarlama","visne-alicilari.html"],["Türkiye üretimi","visne-uretim-bolgeleri.html"],["Dünya üretimi ve ticaret","dunya-visne-uretimi.html"],["Hibeler ve destekler","visne-tarimsal-destekler.html"]]],["Araştırma ve araçlar",[["Araştırma merkezi","arastirma-merkezi.html"],["Bilimsel kaynaklar","bilimsel-kaynaklar.html"],["Video kütüphanesi","videolar.html"],["52 haftalık program","haftalik-visne-bakim-programi.html"],["Fenolojik program","fenolojik-visne-bakim-programi.html"],["Güncel bilgiler","guncel.html"],["Takvim","takvim.html"],["Hesaplayıcılar","araclar.html"],["Akıllı Bahçe","akilli-bahce.html"],["Bahçem","bahcem.html"],["İletişim","iletisim.html"],["Gizlilik ve veri kullanımı","gizlilik.html"]]]];
const social=document.createElement("nav");social.className="vb-footer-social";social.setAttribute("aria-label","Vişne Bahçesi TV sosyal medya");
const socialTitle=document.createElement("strong");socialTitle.textContent="Vişne Bahçesi TV";social.append(socialTitle);
const socialLinks=[["YouTube","https://www.youtube.com/@visnebahcesitv"],["Instagram","https://www.instagram.com/visnebahcesitv/"],["Facebook","https://www.facebook.com/1445078068697876/"],["TikTok","https://www.tiktok.com/@visnebahcesitv"]];
for(const [label,href] of socialLinks){const a=document.createElement("a");a.href=href;a.target="_blank";a.rel="noopener noreferrer";a.textContent=label;a.setAttribute("aria-label",label+" (yeni sekme)");social.append(a);}footer.append(social);
const nav=document.createElement("nav");nav.className="site-footer-v3";nav.setAttribute("aria-label","Alt menü");
for(const [title,links] of groups){const section=document.createElement("div"),heading=document.createElement("h2");heading.textContent=title;section.append(heading);for(const [label,href] of links){const a=document.createElement("a");a.href=href;a.textContent=label;section.append(a);}nav.append(section);}footer.append(nav);
// Hide floating controls while the footer is visible; keep an inline return action.
if("IntersectionObserver" in window){
  const observer=new IntersectionObserver(entries=>{for(const entry of entries){document.body.classList.toggle("vb-footer-visible",entry.isIntersecting);}});
  observer.observe(footer);
  if(!footer.querySelector('.home-footer-actions a[href="#anasayfa"]')){
    const top=document.createElement("button");top.type="button";top.className="vb-footer-top";top.textContent="Sayfanın başına dön ↑";top.addEventListener("click",()=>window.scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"}));footer.append(top);
  }
}
})();

