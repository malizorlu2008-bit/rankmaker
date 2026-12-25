// Kat plani: PLAN verisinden SVG. Oda secilir, "Buraya git" ile gidilir; oyuncunun yeri ve baktigi yon gosterilir.
import {PLAN} from './plan.js';
const NS='http://www.w3.org/2000/svg',el=(a,o={},ic)=>{const e=document.createElementNS(NS,a);for(const k in o)e.setAttribute(k,o[k]);ic&&ic.append(e);return e;};
export const cevir=(m,x,z)=>[m[0]*x+m[2]*z+m[4],m[1]*x+m[3]*z+m[5]];
const icinde=(r,q)=>q[0]>=r[0]-.6&&q[0]<=r[0]+r[2]+.6&&q[1]>=r[1]-.6&&q[1]<=r[1]+r[3]+.6;
export {PLAN};
export function gorunumBul(p){ // oyuncunun bulundugu plan
	const ks=PLAN.find(v=>v.id==='kucuk'),q=cevir(ks.mat,p[0],p[2]);
	if(q[0]>-6&&q[0]<30&&q[1]>-5&&q[1]<30)return p[1]>12?'ust':'kucuk';
	const b=PLAN.find(v=>v.id==='buyuk').kutu;return p[0]>b[0]&&p[0]<b[0]+b[2]&&p[2]>b[1]&&p[2]<b[1]+b[3]?'buyuk':'kulliye';}
export function harita({kutu,yerler,secildi,gorunumAc}){
	let V=PLAN[1],svg=null,sec=null,ben=null,son=null;
	const yerBul=(k)=>{const rs=V.oda[k];return yerler.find(y=>{if((V.id==='ust')!==(y.p[1]>12))return false;const q=cevir(V.mat,y.p[0],y.p[2]);return rs.some(r=>icinde(r,q));});};
	function ciz(id){
		V=PLAN.find(v=>v.id===id)||PLAN[1];sec=null;kutu.textContent='';
		const K=V.kutu||[-262,-16,352,220];svg=el('svg',{viewBox:K.join(' '),role:'img','aria-label':V.ad+' planı. Odalar aşağıdaki listede de var.'});kutu.append(svg);
		const enc=kutu.clientWidth||340,olc=Math.max(K[2]/enc,K[3]/(innerHeight*.62)),px=n=>n*olc; // ekran pikseli -> metre
		const oda=el('g',{},svg);
		for(const k in V.oda){const y=yerBul(k),g=el('g',{class:'oda-g'},oda);
			V.oda[k].forEach(r=>{const e=el('rect',{x:r[0],y:r[1],width:r[2],height:r[3],class:'oda'+(y?' var':'')+(V.id==='ust'?' tah':'')},g);if(y)e.addEventListener('click',()=>isaretle(k,y));});g.dataset.k=k;}
		if(V.id!=='ust')for(const L of V.katman)el('path',{d:L.d,class:'k-'+L.s},svg);else svg.prepend(el('path',{d:V.katman[0].d,class:'k-tahmin'}));
		for(const k in V.oda){const r=V.oda[k].reduce((a,b)=>a[2]*a[3]>=b[2]*b[3]?a:b),ad=yerBul(k)?.ad;if(!ad||ad.length*px(7.6)>r[2]-px(3)||px(15)>r[3])continue;
			const x0=Math.max(r[0],K[0]),x1=Math.min(r[0]+r[2],K[0]+K[2]);if(ad.length*px(7.6)>x1-x0-px(3))continue;const t=el('text',{x:(x0+x1)/2,y:r[1]+r[3]/2,'font-size':px(15),class:'planYazi'},svg);t.textContent=ad;t.dataset.k=k;}
		if(V.id==='kulliye')for(const[ad,x,y,git]of[['Büyük Saray',26,18,'buyuk'],['Küçük Saray',-46,130,'kucuk'],['Kayıkhane',-86,188,null]]){
			const g=el('g',git?{class:'planBag'}:{},svg),w=px(ad.length*8.6+14),h=px(26);el('rect',{x:x-w/2,y:y-h/2,width:w,height:h,rx:px(3),fill:'var(--sir)'},g);const t=el('text',{x,y,'font-size':px(16),class:'planYazi'},g);t.textContent=ad;if(git)g.addEventListener('click',()=>gorunumAc(git));}
		if(V.id==='buyuk'||V.id==='kulliye'){const x=K[0]+K[2]-px(52),y=K[1]+K[3]-px(16);el('path',{d:`M${x} ${y}h${px(30)}m${-px(7)} ${-px(5)}l${px(7)} ${px(5)}l${-px(7)} ${px(5)}`,class:'kuzey','stroke-width':px(1.6)},svg);const t=el('text',{x:x-px(26),y,'font-size':px(14),class:'planYazi'},svg);t.textContent='Kuzey';}
		ben=el('g',{class:'ben'},svg);el('path',{d:`M0 0L${-px(13)} ${-px(30)}Q0 ${-px(38)} ${px(13)} ${-px(30)}Z`,class:'huni'},ben);el('circle',{r:px(7),class:'nokta','stroke-width':px(2)},ben);
		son&&konum(son);secildi(null);}
	function isaretle(k,y){svg.querySelectorAll('.sec').forEach(e=>e.classList.remove('sec'));sec=y;
		svg.querySelectorAll(`[data-k="${k}"] .oda,text[data-k="${k}"]`).forEach(e=>e.classList.add('sec'));secildi(y);}
	function konum(d){son=d;if(!ben||!d||!d.p)return;const id=gorunumBul(d.p),var_=V.id==='kulliye'||id===V.id;ben.style.display=var_?'':'none';if(!var_)return;
		const q=cevir(V.mat,d.p[0],d.p[2]),a=d.yon*Math.PI/180,u=cevir(V.mat,d.p[0]+Math.sin(a),d.p[2]-Math.cos(a));
		ben.setAttribute('transform',`translate(${q[0]} ${q[1]}) rotate(${Math.atan2(u[0]-q[0],-(u[1]-q[1]))*180/Math.PI})`);}
	return{ciz,konum,secili:()=>sec,gorunum:()=>V.id};
}
