import {duvar} from './duvar.js';
import {harita,PLAN,gorunumBul} from './harita.js';
import {joystick} from './joystick.js';
const $=i=>document.getElementById(i),kok=document.documentElement,q=new URLSearchParams(location.search);
const sakin=matchMedia('(prefers-reduced-motion:reduce)').matches,dokunmatik=matchMedia('(pointer:coarse)').matches||q.has('dokun');
const sakla={al(k){try{return localStorage.getItem('kubadabad.'+k);}catch{return null;}},koy(k,v){try{localStorage.setItem('kubadabad.'+k,v);}catch{}}};
const bekle=ms=>new Promise(r=>setTimeout(r,ms));
const YOL='M50 0 64.6 14.6H85.4V35.4L100 50 85.4 64.6V85.4H64.6L50 100 35.4 85.4H14.6V64.6L0 50 14.6 35.4V14.6H35.4Z';
const DUZEY={ // yildiz ne kadar doluysa bilgi o kadar saglam
	kazi:['Kazıda bulundu','Parçası, izi ya da tamamı kazıda çıktı. Eksik kalan yeri tamamlandıysa kartta yazar.',`<path d="${YOL}" fill="currentColor"/>`],
	cini:['Saray çinisinde resmedilmiş','Kendisi bulunmadı. Sarayın kendi çinilerinde resmi var, biçimi oradan alındı.',`<path d="${YOL}" fill="none" stroke="currentColor" stroke-width="9"/><path d="M50 27 73 50 50 73 27 50Z" fill="currentColor"/>`],
	donem:['Dönem örneği','Kubadabad’da bulunmadı. Aynı yüzyıldan, başka yerde korunmuş bir örneğe bakılarak yapıldı.',`<path d="${YOL}" fill="none" stroke="currentColor" stroke-width="9"/><path d="M50 4V96L36 84H16V64L2 50 16 36V16H36Z" fill="currentColor"/>`],
	tahmin:['Tahmin','Doğrudan bir kanıt yok. Plandan ve benzer yapılardan çıkarıldı.',`<path d="${YOL}" fill="none" stroke="currentColor" stroke-width="9" stroke-dasharray="17 11"/>`]};
const rozet=(e,d)=>{const s=DUZEY[d]||DUZEY.tahmin;e.className='duzey d-'+d;e.innerHTML=`<svg viewBox="0 0 100 100" aria-hidden="true">${s[2]}</svg>`;e.append(s[0]);};
if(dokunmatik)kok.classList.add('dokun');
const ekran=()=>kok.classList.toggle('dik',innerWidth<640);ekran();addEventListener('resize',ekran);

let motor=null,BILGI=new Map(),YER={yerler:[],odaadi:{}},hazir=false,girildi=false,plan=null,kartOdak=null;
const olay=new EventTarget(),D=duvar($('duvarTuval'),new URL('../../css/cini.webp',import.meta.url).href,sakin);
function uyar(m,yenile){$('uyari').hidden=!m;if(!m)return;$('uyari').querySelector('p').textContent=m;const b=$('uyari').querySelector('button');b.hidden=!yenile;b.onclick=()=>location.reload();}

/* acilis */
$('acilisTarif').innerHTML=$(dokunmatik?'tarifTel':'tarifBil').innerHTML; // kendi sayfamizin sabit metni
function ilerle(o,m){const y=Math.round(o*100);$('yukle').setAttribute('aria-valuenow',y);$('yukle').firstElementChild.style.transform=`scaleX(${o})`;D.oran(o);if(!hazir&&!bekleyen)$('yukleYazi').textContent=(m||'Yükleniyor')+', yüzde '+y;}
let bekleyen=false,enOran=0;
olay.addEventListener('yukleme',e=>{if(hazir)return;enOran=Math.max(enOran,Math.min(.99,e.detail.oran||0));ilerle(enOran,e.detail.metin);});
olay.addEventListener('hazir',()=>{if(hazir)return;ilerle(1);hazir=true;$('gir').removeAttribute('aria-disabled');$('acilisYazi').classList.add('bitti');$('yukleYazi').textContent='Saray hazır.';if(bekleyen)gir();});
$('gir').addEventListener('click',()=>{if(hazir)gir();else{bekleyen=true;$('yukleYazi').textContent='Hazır olur olmaz içeri gireceksiniz.';}});
function gir(){if(girildi)return;girildi=true;$('hud').hidden=false;const a=$('acilis');a.classList.add('git');a.inert=true;setTimeout(()=>{a.remove();D.kapat();},sakin?0:750);$('tuval').inert=false;$('tuval').focus({preventScroll:true});
	odaGoster(motor.durum().oda);if(!dokunmatik){const i=$('ipucu');i.textContent='W A S D ile yürüyün, fareyle sürükleyerek bakın.';i.classList.add('gor');const kapa=()=>{i.classList.remove('gor');removeEventListener('keydown',kapa);};setTimeout(()=>addEventListener('keydown',kapa),400);setTimeout(kapa,9000);}}

/* isik, kalite, bilgi isaretleri: acilis ile ayarlar ayni degeri gosterir */
let isikSira=Promise.resolve();
function isik(d,ilk){kok.dataset.isik=d;document.querySelector('meta[name=theme-color]').content=d==='aksam'?'#291728':'#0a7c83';for(const r of document.querySelectorAll('input[name^=isik]'))r.checked=r.value===d;sakla.koy('isik',d);if(!motor)return;
	isikSira=isikSira.then(async()=>{if(kok.dataset.isik!==d)return;if(!ilk&&girildi)$('isikNot').textContent=d==='aksam'?'Kandiller yakılıyor…':'Gün ışığı geliyor…';try{await motor.isik(d);$('isikNot').textContent='Akşam seçilince saray kandil ışığıyla aydınlanır.';}catch(h){console.error(h);$('isikNot').textContent='Işık değiştirilemedi. Bağlantınızı denetleyip yeniden seçin.';}});}
document.addEventListener('change',e=>{const t=e.target;if(t.name==='isik1'||t.name==='isik2')isik(t.value);else if(t.name==='kalite'){sakla.koy('kalite',t.value);motor?.kalite(t.value);}else if(t.id==='ayarBilgi'){sakla.koy('bilgi',t.checked?1:0);motor?.bilgiGoster(t.checked);}});

/* oda adi */
let odaT=0,sonOda=null;
// motor acik havada yalniz 'dis' der; avlu ile terasi yerinden ayir
function disAd(){const[x,,z]=motor.durum().p;return x>7&&x<22.4&&z>.8&&z<32?'avlu':x>49.5&&x<76&&z>5.5&&z<45?'teras':'dis';}
function odaGoster(k){if(k==='dis'&&motor)k=disAd();if(!girildi||!k||k===sonOda)return;sonOda=k;const ad=YER.odaadi[k];const e=$('oda');clearTimeout(odaT);if(!ad){e.classList.remove('gor');return;}
	const[,a,s]=ad.match(/^(.*?)(?: \((.*)\))?$/);adYaz(a,s);}
function adYaz(a,s){const e=$('oda');clearTimeout(odaT);e.textContent=a;if(s){const m=document.createElement('small');m.textContent=s;e.append(m);}e.classList.add('gor');odaT=setTimeout(()=>e.classList.remove('gor'),3800);}
olay.addEventListener('oda',e=>odaGoster(e.detail.ad));olay.addEventListener('kare',()=>{if(['dis','avlu','teras'].includes(sonOda))odaGoster('dis');});

/* bilgi karti */
function kart(k){const b=BILGI.get(k);if(!b||!girildi)return;$('kartBaslik').textContent=b.baslik;rozet($('kartDuzey'),b.duzey);$('kartMetin').textContent=b.metin;$('kartMuze').textContent=b.muze;$('kartMuzeSatir').hidden=!b.muze;$('kartKaynak').textContent=b.kaynak;
	J.birak();$('kart').hidden=false;$('kart').style.transform='';$('kart').querySelector('.kay').scrollTop=0;kok.classList.add('kartAcik');$('kart').focus({preventScroll:true});}
function kartKapa(){if($('kart').hidden)return;$('kart').hidden=true;kok.classList.remove('kartAcik');$('tuval').focus({preventScroll:true});}
olay.addEventListener('bilgi',e=>kart(e.detail.k));$('kartKapat').addEventListener('click',kartKapa);
{let y0=null;const u=$('kartUst'),K=$('kart');u.addEventListener('pointerdown',e=>{if(innerWidth>=640||e.target.closest('button'))return;y0=e.clientY;u.setPointerCapture(e.pointerId);});
	u.addEventListener('pointermove',e=>{if(y0!==null)K.style.transform=`translateY(${Math.max(0,e.clientY-y0)}px)`;});const bit=e=>{if(y0===null)return;const d=e.clientY-y0;y0=null;if(d>70)kartKapa();else K.style.transform='';};u.addEventListener('pointerup',bit);u.addEventListener('pointercancel',bit);}

/* menu */
const sekme=[...document.querySelectorAll('[role=tab]')];
function sekmeAc(s,odak){for(const t of sekme){const a=t===s;t.setAttribute('aria-selected',a);t.tabIndex=a?0:-1;$(t.getAttribute('aria-controls')).hidden=!a;}if(odak)s.focus();if(s.id==='s-gez'&&plan)planCiz(plan.gorunum());}
sekme.forEach((t,i)=>{t.addEventListener('click',()=>sekmeAc(t));t.addEventListener('keydown',e=>{const n={ArrowRight:i+1,ArrowLeft:i-1,Home:0,End:sekme.length-1}[e.key];if(n!==undefined){e.preventDefault();sekmeAc(sekme[(n+sekme.length)%sekme.length],true);}});});
function planCiz(id){for(const r of $('planSec').querySelectorAll('input'))r.checked=r.value===id;plan.ciz(id);if(motor)plan.konum(motor.durum());}
function menuAc(){if(!girildi||!$('menu').hidden)return;J.birak();kartKapa();$('menu').hidden=false;motor.duraklat(true);for(const e of[$('hud'),$('tuval')])e.inert=true;sekmeAc(sekme[0]);planCiz(gorunumBul(motor.durum().p));$('menuKapat').focus({preventScroll:true});}
function menuKapa(){if($('menu').hidden)return;$('menu').hidden=true;for(const e of[$('hud'),$('tuval')])e.inert=false;motor.duraklat(false);$('menuAc').focus({preventScroll:true});}
$('menuAc').addEventListener('click',menuAc);$('menuKapat').addEventListener('click',menuKapa);
$('menu').addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape')return menuKapa();if(e.key!=='Tab')return;const o=[...$('menu').querySelectorAll('button,input,a[href],[tabindex="0"]')].filter(x=>x.tabIndex>=0&&x.getClientRects().length),a=o[0],z=o.at(-1);if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}});
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if(e.key==='Escape')kartKapa();else if((e.key==='m'||e.key==='M')&&girildi)menuAc();});
$('kart').addEventListener('keydown',e=>{if(/^(Tab|Escape|m|M|w|a|s|d|W|A|S|D)$/.test(e.key))return;e.stopPropagation();});
const perde=document.createElement('div');perde.id='perde';$('hud').before(perde);
async function git(y){menuKapa();perde.classList.add('gor');if(!sakin)await bekle(230);sonOda=null;try{await motor.git({p:y.p,yon:y.yon});}finally{perde.classList.remove('gor');$('tuval').focus({preventScroll:true});}adYaz(y.ad,y.grup);}
function menuKur(){
	for(const v of PLAN){const l=document.createElement('label'),i=document.createElement('input'),s=document.createElement('span');i.type='radio';i.name='plan';i.value=v.id;s.textContent=v.ad;l.append(i,s);$('planSec').append(l);i.addEventListener('change',()=>planCiz(v.id));}
	plan=harita({kutu:$('planKutu'),yerler:YER.yerler,gorunumAc:planCiz,secildi(y){$('planYazi').textContent=y?y.ad+', '+y.grup:'Gitmek istediğiniz odaya dokunun.';$('planGit').hidden=!y;}});
	$('planGit').addEventListener('click',()=>plan.secili()&&git(plan.secili()));addEventListener('resize',()=>{if(!$('menu').hidden&&!$('p-gez').hidden)planCiz(plan.gorunum());});
	const gr=new Map();for(const y of YER.yerler)(gr.get(y.grup)||gr.set(y.grup,[]).get(y.grup)).push(y);
	for(const[g,l]of gr){const s=document.createElement('section'),h=document.createElement('h3'),u=document.createElement('ul');h.textContent=g;for(const y of l){const li=document.createElement('li'),b=document.createElement('button');b.type='button';b.textContent=y.ad;b.addEventListener('click',()=>git(y));li.append(b);u.append(li);}s.append(h,u);$('yerler').append(s);}
	for(const d in DUZEY){const li=document.createElement('li'),a=document.createElement('p'),b=document.createElement('p');rozet(a,d);b.textContent=DUZEY[d][1];li.append(a,b);$('duzeyler').append(li);}
	for(const a of document.querySelectorAll('.kaynaklar a')){a.target='_blank';a.rel='noopener';}
}
const J=joystick($('joy'),$('topuz'),{gez:(x,y)=>motor?.gez(x,y),kos:b=>motor?.kos(b)});
document.addEventListener('visibilitychange',()=>{if(motor&&girildi&&$('menu').hidden)motor.duraklat(document.hidden);});
olay.addEventListener('kayip',()=>uyar('Görüntü bir an durdu, geri getiriliyor.'));olay.addEventListener('geldi',()=>uyar(''));

(async()=>{
	const i0=sakla.al('isik')==='aksam'?'aksam':'gunduz',k0=sakla.al('kalite')||'oto',b0=sakla.al('bilgi')!=='0';isik(i0);$('ayarBilgi').checked=b0;for(const r of document.querySelectorAll('[name=kalite]'))r.checked=r.value===k0;
	const json=async u=>{const r=await fetch(new URL('../../data/'+u,import.meta.url));if(!r.ok)throw new Error(u+' '+r.status);return r.json();};
	try{
		const sahte=q.has('sahte');if(!sahte&&!document.createElement('canvas').getContext('webgl2')){uyar('Bu tarayıcı üç boyutlu görüntüyü açamıyor. Tarayıcınızı güncelleyin ya da güncel bir Chrome, Safari, Firefox ile deneyin.');return;}
		const[m,b,y]=await Promise.all([import(sahte?'./sahte.js':'../motor/index.js'),json('bilgi.json'),json('yerler.json')]);
		BILGI=new Map(b.map(x=>[x.k,x]));YER=y;menuKur();
		motor=await m.baslat({tuval:$('tuval'),olay,baslangic:YER.yerler[0],...(k0==='oto'?{}:{kalite:k0})});
		if(q.get('test')==='1')window.MOTOR=motor;
		motor.bilgiGoster(b0);if(kok.dataset.isik!=='gunduz')isik(kok.dataset.isik,true);if(q.has('gir'))hazir?gir():bekleyen=true;
	}catch(h){console.error(h);uyar('Saray yüklenemedi. İnternet bağlantınızı denetleyip yeniden deneyin.',true);}
})();
