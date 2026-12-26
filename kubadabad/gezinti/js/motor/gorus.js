// Hangi yerden hangi gruplar gorunur: onceden hesaplanmis kume (data/gor.json) + bakis yonunde canli emniyet isinlari (yalniz ekler)
import {T} from './golge.js';
export function gorusKur(odalar,carp,G){
	const ic=odalar.filter(o=>o.tur!=='dis'),v=new T.Vector3(),a=new T.Vector3(),b=new T.Vector3(),d=new T.Vector3(),ad={};for(const o of odalar)ad[o.ad]=o;
	const icinde=(o,p,pay=0)=>o.kutular.some(k=>{v.copy(p).applyMatrix4(k.ters);return v.x>k.a.x-pay&&v.x<k.b.x+pay&&v.y>k.a.y-pay&&v.y<k.b.y+pay&&v.z>k.a.z-pay&&v.z<k.b.z+pay;});
	const bul=(p,pay)=>{for(const o of ic)if(icinde(o,p,pay))return o;return null;};
	// 'd_bs-3': d_bs'nin baska isik haritasindaki parcasi, onunla birlikte gorunur
	const kume=L=>{const s=new Set(L.map(i=>ad[G.adlar[i]]).filter(Boolean));for(const o of odalar){const i=o.ad.indexOf('-');if(i>0&&s.has(ad[o.ad.slice(0,i)]))s.add(o);}return s;},disVar=s=>{for(const o of s)if(o.tur==='dis')return true;return false;};
	for(const o of ic){const L=G?.oda?.[o.ad];o.gor=L?kume(L):new Set(odalar);o.gor.add(o);o.disGor=disVar(o.gor);}
	const H=G?.hucre||8,hc=new Map(),hk=[];for(const k in G?.dis||{}){hc.set(k,kume(G.dis[k]));hk.push(k.split(',').map(Number));}
	const hepsi=new Set(odalar),yakin=new Map();
	function hucre(p){const i=Math.floor(p.x/H),j=Math.floor(p.z/H),k=i+','+j;let s=hc.get(k)||yakin.get(k);if(s)return s;let en=1e9,e=null;for(const [x,z] of hk){const u=(x-i)**2+(z-j)**2;if(u<en){en=u;e=x+','+z;}}s=e?new Set(hc.get(e)):hepsi;yakin.set(k,s);return s;}
	return{ic,bul,icinde,hucre,hazir:!!G,
		kume:(o,p)=>o?o.gor:hucre(p),
		canli(kam,oda,n=8){
			const s=oda?oda.gor:hucre(kam.position);
			for(let i=0;i<n;i++){b.set(Math.random()*2-1,Math.random()*2-1,.5).unproject(kam);d.copy(b).sub(kam.position).normalize();const h=carp.isin(kam.position,d,120);
				if(!h){if(oda)oda.disGor=true;continue;}
				a.copy(h.point).addScaledVector(d,-.05);const o=bul(a,.25);if(o)s.add(o);else if(oda)oda.disGor=true;}
		}};
}
