// Tek surekli harita. Parmakla kaydirilir, iki parmakla yakinlastirilir; dokunulan yere gidilir.
// Dunya duzlemi: X (kuzey) saga, Z asagi. Kucuk Saray kendi ekseninde cizilir, PLAN.ksmat ile dunyaya doner.
import {PLAN as P} from './plan.js';
// gol cizim sinirinda bitmesin
for(const g of P.gol)for(const q of g){if(q[1]>=249)q[1]=900;if(q[0]>=129)q[0]=900;if(q[0]<=-368)q[0]=-900;}
const NS='http://www.w3.org/2000/svg',el=(a,o={},ic)=>{const e=document.createElementNS(NS,a);for(const k in o)e.setAttribute(k,o[k]);ic&&ic.append(e);return e;};
const M=P.ksmat,ksDunya=(u,v)=>[M[0]*u+M[2]*v+M[4],M[1]*u+M[3]*v+M[5]],ksYerel=(x,z)=>{const a=x-M[4],b=z-M[5];return[M[0]*a+M[1]*b,M[2]*a+M[3]*b];}; // donme: ters=devrik
const icinde=(r,x,y,t=0)=>x>=r[0]-t&&x<=r[0]+r[2]+t&&y>=r[1]-t&&y<=r[1]+r[3]+t;
const cokgen=(p,x,y)=>{let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const[a,b]=p[i],[d,e]=p[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c;}return c;};
const yakinKenar=(p,x,y)=>{let en=null,u=1e9;for(let i=0,j=p.length-1;i<p.length;j=i++){const[a,b]=p[j],dx=p[i][0]-a,dy=p[i][1]-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1))),q=[a+dx*t,b+dy*t],m=Math.hypot(q[0]-x,q[1]-y);if(m<u){u=m;en=q;}}return{q:en,u};};
const oran=(o,x,y,t)=>{let en=null,b=1e9;for(const k in o)for(const r of o[k])if(icinde(r,x,y,t)&&r[2]*r[3]<b){b=r[2]*r[3];en=k;}return en;}; // ust uste binenlerde kucugu
const golde=(x,z)=>P.gol.some(g=>cokgen(g,x,z));
const KSB=[0,0,22.97,24.2];
export const GORUNUM=[{id:'kulliye',ad:'Bütünü',k:[-160,-30,250,225]},{id:'buyuk',ad:'Büyük Saray',k:[-2,-3,79,50]},{id:'kucuk',ad:'Küçük Saray',k:[-66,108,38,42]},{id:'ust',ad:'Üst kat',k:[-66,108,38,42]}];
/** dunya noktasinin oda anahtari; p=[x,y,z] */
export function yerBul(p){const[x,y,z]=p,[u,v]=ksYerel(x,z);
	if(icinde(KSB,u,v,.4)){const k=y>12?oran(P.ustoda,u,v,.5):oran(P.ksoda,u,v,.5);if(k)return k;}
	if(cokgen(P.khkutu,x,z))return'kayikhane';
	const k=oran(P.bsoda,x,z,0)||oran(P.bsoda,x,z,.55);if(k)return k;
	return'dis';}
export function binaBul(x,z,t=5){for(const b of P.bina)if(b.ad&&(cokgen(b.p,x,z)||yakinKenar(b.p,x,z).u<t))return b;return null;}
export const kiyida=(x,z,t=11)=>golde(x,z)||P.gol.some(g=>yakinKenar(g,x,z).u<t);
const orta=r=>[r[0]+r[2]/2,r[1]+r[3]/2];
function odaOrta(k){const o=P.bsoda[k];if(o)return orta(o[0]);const r=(P.ksoda[k]||P.ustoda[k]);return r?ksDunya(...orta(r[0])):null;}

/** haritada dokunulan yer -> {p,yon,k} ; kat: 'alt'|'ust' */
export function hedefBul(motor,x,z,kat,yerler){
	const[u,v]=ksYerel(x,z),ks=icinde(KSB,u,v,.6),dokunulan=ks?oran(kat==='ust'?P.ustoda:P.ksoda,u,v,.3):cokgen(P.khkutu,x,z)?'kayikhane':oran(P.bsoda,x,z,.2);
	const ustte=ks&&kat==='ust',bs=icinde([0,0,58.5,33],x,z)||icinde([5,33,17,9],x,z)||icinde(P.bsoda.teras[0],x,z);
	const in_=(a,b,y)=>{if(!motor.inebilir)return null;const q=motor.inebilir(a,b,y);return q?Array.isArray(q)?q:q.p:null;};
	const kot=ustte?14.6:ks?6.8:dokunulan==='kayikhane'?.95:bs?7.6:null,yerel=yerler.filter(y=>yerBul(y.p)===dokunulan&&dokunulan!=='dis'&&(y.p[1]>12)===ustte);
	let p=null,a=x,b=z;
	if(!dokunulan&&!ks&&!bs){ // kapali yapilarin icine degil onune; golde en yakin kiyi
		for(const g of P.bina)if(cokgen(g.p,x,z)){const{q}=yakinKenar(g.p,x,z),n=Math.hypot(q[0]-x,q[1]-z)||1;a=q[0]+(q[0]-x)/n*2.5;b=q[1]+(q[1]-z)/n*2.5;}
		if(golde(a,b)){let g0=null,k=1e9;for(const g of P.gol)if(cokgen(g,a,b)){const r=yakinKenar(g,a,b);if(r.u<k){k=r.u;g0=r.q;}}
			if(g0){const dx=(g0[0]-a)/(k||1),dz=(g0[1]-b)/(k||1);for(const e of[1.5,3,5,8,12]){p=in_(g0[0]+dx*e,g0[1]+dz*e,null);if(p&&p[1]>-.6)break;p=null;}if(!p){a=g0[0];b=g0[1];}}}}
	p=p||in_(a,b,kot);
	if(dokunulan&&p&&yerBul(p)!==dokunulan)p=null; // yan odaya dusmesin
	if(!p&&dokunulan){const o=odaOrta(dokunulan);if(o)p=in_(o[0],o[1],kot);if(p&&yerBul(p)!==dokunulan)p=null;if(!p&&yerel[0])return{p:yerel[0].p,yon:yerel[0].yon,k:dokunulan};}
	if(!p)for(const r of[3,6,10,15,22,30]){const n=8+r/2|0;for(let i=0;i<n&&!p;i++){const f=i*2*Math.PI/n;p=in_(a+Math.cos(f)*r,b+Math.sin(f)*r,kot);}if(p)break;}
	if(!p){let k=1e9;for(const y of yerler){const m=Math.hypot(y.p[0]-x,y.p[2]-z)+((y.p[1]>12)===ustte?0:9);if(m<k){k=m;p=y.p;}}}
	const k=yerBul(p);let h=null; // nereye bakilsin
	const y=yerler.filter(e=>yerBul(e.p)===k&&k!=='dis')[0],D=Math.PI/180;
	if(k==='teras')return{p,yon:y?y.yon:110,k};
	if(k==='avlu')h=[23,9.8];else if(y)h=[y.p[0]+Math.sin(y.yon*D)*3.5,y.p[2]-Math.cos(y.yon*D)*3.5];else if(k!=='dis')h=odaOrta(k);
	else{const g=binaBul(p[0],p[2],8);h=g?[g.p.reduce((s,q)=>s+q[0],0)/g.p.length,g.p.reduce((s,q)=>s+q[1],0)/g.p.length]:[[30,16],ksDunya(11.5,12)].sort((q,w)=>Math.hypot(q[0]-p[0],q[1]-p[2])-Math.hypot(w[0]-p[0],w[1]-p[2]))[0];}
	if(h&&Math.hypot(h[0]-p[0],h[1]-p[2])<1.2)h=null;
	return{p,k,yon:h?(Math.atan2(h[0]-p[0],-(h[1]-p[2]))/D+360)%360:y?y.yon:undefined};
}

export function harita({kutu,adi,dokunuldu,gorunumDegisti,sakin}){
	const svg=el('svg',{'aria-hidden':'true'},kutu),G=el('g',{},svg),yazi=document.createElement('div');yazi.className='h-yazi';yazi.setAttribute('aria-hidden','true');kutu.append(yazi);
	for(const g of P.gol)el('path',{d:'M'+g.map(q=>q.join(' ')).join('L')+'Z',class:'h-gol'},G);
	el('path',{d:P.zemin,class:'h-acik'},G);el('path',{d:P.sur,class:'h-sur'},G);el('path',{d:P.yapi,class:'h-yapi'},G);
	el('path',{d:'M'+P.khkutu.map(q=>q.join(' ')).join('L')+'Z',class:'h-oda'},G);el('path',{d:P.kh,class:'h-kh'},G);
	const kare=(r,c,ic)=>el('rect',{x:r[0],y:r[1],width:r[2],height:r[3],class:c},ic),bs=el('g',{},G);
	for(const r of[[.6,.6,58,31.8],[5.6,33,15.8,8.6]])kare(r,'h-oda',bs);kare([48.6,6,12,27.5],'h-acik',bs);kare(P.bsoda.avlu[0],'h-acik',bs);for(const k of['avluD1','avluD2'])kare(P.bsoda[k][0],'h-oda',bs);el('path',{d:P.bs,class:'h-duvar'},bs);
	const ks=el('g',{transform:`matrix(${M})`},G),alt=el('g',{},ks),ust=el('g',{},ks);kare([.4,.4,22.2,23.4],'h-oda',alt);el('path',{d:P.ks,class:'h-duvar'},alt);el('path',{d:P.ksbas,class:'h-basamak'},alt);
	kare(KSB,'h-ustduvar',ust);for(const k in P.ustoda)for(const r of P.ustoda[k])kare(r,'h-oda tah',ust);
	const ben=document.createElement('i');ben.className='h-ben';ben.innerHTML='<svg viewBox="-40 -40 80 80"><path class="huni" d="M0 0-17-34Q0-42 17-34Z"/><circle r="8"/></svg>';
	const isaret=document.createElement('div');isaret.className='h-isaret';isaret.hidden=true;isaret.innerHTML='<svg viewBox="0 0 100 100"><path d="M50 0 64.6 14.6H85.4V35.4L100 50 85.4 64.6V85.4H64.6L50 100 35.4 85.4H14.6V64.6L0 50 14.6 35.4V14.6H35.4Z"/></svg><b></b>';kutu.append(ben,isaret);
	const c2=document.createElement('canvas').getContext('2d'),olc=s=>{c2.font='500 15px Rosario,sans-serif';return c2.measureText(s).width;},E=[];
	const ekle=(ad,x,z,w,h,kat,uz)=>{if(!ad)return;const e=document.createElement('span');e.textContent=ad;if(uz)e.className='uz '+uz;yazi.append(e);E.push({e,x,z,w,h,kat,uz,tam:0,soz:ad.split(' ')});};
	const enb=rs=>rs.reduce((a,b)=>a[2]*a[3]>=b[2]*b[3]?a:b);
	for(const k in P.bsoda){const r=enb(P.bsoda[k]);let q=orta(r),h=r[3];if(k==='avlu'){q=[14.5,17];h=14;}ekle(adi(k)[0],q[0],q[1],r[2],h);}
	for(const[o,kat]of[[P.ksoda,'alt'],[P.ustoda,'ust']])for(const k in o){const r=enb(o[k]),q=ksDunya(...orta(r));ekle(adi(k)[0].replace(/^Üst kat(ta)? /,s=>'').replace(/^./,s=>s==='i'?'İ':s.toUpperCase()).replace(/^Odası/,'Oda').replace(/^Sofası/,'Sofa'),q[0],q[1],r[2]*.95,r[3]*.9,kat);}
	ekle('Büyük Saray',29,16,0,0,0,'saray');ekle('Küçük Saray',...ksDunya(11.5,12),0,0,0,'saray');ekle('Kayıkhane',-86,160,0,0,0,'yapi');ekle('Beyşehir Gölü',60,130,0,0,0,'gol');
	for(const b of P.bina)if(b.ad&&!/hamamı/.test(b.ad))ekle(b.ad,b.p.reduce((s,q)=>s+q[0],0)/b.p.length,b.p.reduce((s,q)=>s+q[1],0)/b.p.length,0,0,0,'yapi');
	let W=0,H=0,s=1,cx=0,cz=0,kat='alt',id='buyuk',son=null,isr=null,raf=0,uc=0,isT=0;
	const sinir=()=>{const m=Math.min(W/P.kutu[2],H/P.kutu[3]);s=Math.max(m,Math.min(42,s));cx=Math.max(P.kutu[0],Math.min(P.kutu[0]+P.kutu[2],cx));cz=Math.max(P.kutu[1],Math.min(P.kutu[1]+P.kutu[3],cz));};
	const px=(x,z)=>[(x-cx)*s+W/2,(z-cz)*s+H/2],dunya=(a,b)=>[(a-W/2)/s+cx,(b-H/2)/s+cz],koy=(e,x,z,ek='')=>{const[a,b]=px(x,z);e.style.transform=`translate(${a.toFixed(1)}px,${b.toFixed(1)}px)${ek}`;return[a,b];};
	function ciz(){raf=0;sinir();G.setAttribute('transform',`translate(${W/2-cx*s} ${H/2-cz*s}) scale(${s})`);G.style.setProperty('--k',1/s);alt.style.display=kat==='alt'?'':'none';ust.style.display=kat==='ust'?'':'none';
		for(const q of E){let g;if(q.uz)g=q.uz==='gol'||(q.uz==='saray'?s<4.6:s<9&&s>.9);
			else{if(!q.tam){q.tam=olc(q.soz.join(' '))+6;q.en=Math.max(...q.soz.map(olc))+6;}const w=q.w*s,h=q.h*s;g=s>=4.6&&(!q.kat||q.kat===kat)&&w>q.en&&h>17*Math.min(q.soz.length,Math.ceil(q.tam/w));if(g)q.e.style.width=Math.min(w,q.tam)+'px';}
			q.e.hidden=!g;if(g)koy(q.e,q.x,q.z,q.uz&&q.uz!=='gol'?` translate(-50%,-100%) translateY(${-Math.max(12,13*s)}px)`:' translate(-50%,-50%)');}
		if(son){koy(ben,son.p[0],son.p[2],` rotate(${son.yon}deg)`);}if(isr)koy(isaret,isr[0],isr[1]);}
	const iste=()=>{raf||(raf=requestAnimationFrame(ciz));};
	function boyut(){const r=kutu.getBoundingClientRect();if(!r.width)return false;W=r.width;H=r.height;svg.setAttribute('width',W);svg.setAttribute('height',H);iste();return true;}
	new ResizeObserver(boyut).observe(kutu);
	function uc_(x,z,s1,an){cancelAnimationFrame(uc);if(sakin||an){cx=x;cz=z;s=s1;iste();return;}const a=[cx,cz,Math.log(s)],b=[x,z,Math.log(s1)],t0=performance.now();const f=t=>{const k=Math.min(1,(t-t0)/380),e=1-(1-k)**3;cx=a[0]+(b[0]-a[0])*e;cz=a[1]+(b[1]-a[1])*e;s=Math.exp(a[2]+(b[2]-a[2])*e);iste();if(k<1)uc=requestAnimationFrame(f);};uc=requestAnimationFrame(f);}
	function gorunum(i,an){id=i;kat=i==='ust'?'ust':'alt';boyut();const v=GORUNUM.find(g=>g.id===i).k,s1=Math.min(W/v[2],H/v[3])*.98,x=v[0]+v[2]/2,z=v[1]+v[3]/2;uc_(x,z,s1,an);gorunumDegisti(i);}
	const yakin=(k,a=W/2,b=H/2)=>{const[x,z]=dunya(a,b);s*=k;sinir();cx=x-(a-W/2)/s;cz=z-(b-H/2)/s;iste();};
	const T=new Map();let yol=0,t0=0,cok=false;const yer=e=>{const r=kutu.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top];};
	kutu.addEventListener('pointerdown',e=>{if(e.target.closest('button')||e.button>0)return;cancelAnimationFrame(uc);T.set(e.pointerId,yer(e));try{kutu.setPointerCapture(e.pointerId);}catch{}if(T.size===1){yol=0;t0=performance.now();cok=false;}else cok=true;});
	kutu.addEventListener('pointermove',e=>{const a=T.get(e.pointerId);if(!a)return;const b=yer(e);
		if(T.size===1){yol+=Math.hypot(b[0]-a[0],b[1]-a[1]);if(yol>7||cok){cx-=(b[0]-a[0])/s;cz-=(b[1]-a[1])/s;iste();}}
		else{const o=[...T].find(q=>q[0]!==e.pointerId)[1],d0=Math.hypot(a[0]-o[0],a[1]-o[1]),d1=Math.hypot(b[0]-o[0],b[1]-o[1]);cx-=(b[0]-a[0])/2/s;cz-=(b[1]-a[1])/2/s;if(d0>5)yakin(d1/d0,(b[0]+o[0])/2,(b[1]+o[1])/2);}
		T.set(e.pointerId,b);});
	for(const t of['pointerup','pointercancel'])kutu.addEventListener(t,e=>{const a=T.get(e.pointerId);if(!a)return;T.delete(e.pointerId);if(t==='pointerup'&&!T.size&&!cok&&yol<=7&&performance.now()-t0<700)dokunuldu(...dunya(...a),kat);});
	kutu.addEventListener('wheel',e=>{e.preventDefault();cancelAnimationFrame(uc);yakin(Math.exp(-e.deltaY*.0016),...yer(e));},{passive:false});
	kutu.addEventListener('keydown',e=>{const d={ArrowLeft:[-60,0],ArrowRight:[60,0],ArrowUp:[0,-60],ArrowDown:[0,60]}[e.key];if(d){cx+=d[0]/s;cz+=d[1]/s;iste();}else if(e.key==='+')yakin(1.4);else if(e.key==='-')yakin(1/1.4);else return;e.preventDefault();});
	return{gorunum,yakin,id:()=>id,
		ac(d){son=d;isr=null;isaret.hidden=true;const k=yerBul(d.p);gorunum(d.p[1]>12?'ust':P.ksoda[k]?'kucuk':P.bsoda[k]?'buyuk':'kulliye',true);if(k!=='dis'){s=Math.max(s,Math.min(W/42,14));cx=d.p[0];cz=d.p[2];const v=GORUNUM.find(g=>g.id===id).k,yw=W/s/2,yh=H/s/2;cx=v[2]<2*yw?v[0]+v[2]/2:Math.max(v[0]+yw,Math.min(v[0]+v[2]-yw,cx));cz=v[3]<2*yh?v[1]+v[3]/2:Math.max(v[1]+yh,Math.min(v[1]+v[3]-yh,cz));}else{cx=d.p[0];cz=d.p[2];}iste();},
		isaretle(x,z,ad){isr=[x,z];isaret.querySelector('b').textContent=ad;isaret.hidden=false;isaret.classList.remove('yeni');void isaret.offsetWidth;isaret.classList.add('yeni');clearTimeout(isT);iste();}};
}
