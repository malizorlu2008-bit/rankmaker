import {T,malzemeKur,yuzeyDokusu,yuzeySinifi} from './golge.js';
import {yukleyiciKur} from './yukle.js';
import {carpismaKur,gezginKur} from './carpisma.js';
import {probKur} from './prob.js';
import {gorusKur} from './gorus.js';
import {alevKur} from './alev.js';
import {suKur} from './su.js';
import {islemeKur} from './isleme.js';
import {bilgiKur} from './bilgi.js';
import {girdiKur} from './girdi.js';
const KADEME={dusuk:{po:1.0,prob:64,probN:5,ayna:0,doku:.5,lm:.5,aniso:2,isi:false},orta:{po:2,prob:128,probN:8,ayna:384,doku:.5,lm:1,aniso:4,isi:true},yuksek:{po:2,prob:256,probN:12,ayna:1024,doku:1,lm:1,aniso:8,isi:true}};
const GOK={gunduz:{r:[.42,.58,.86],g:[-112,36],gr:[42,36,29],cam:[1.0,1.06,1.12]},aksam:{r:[.055,.060,.085],g:[-112,-4],gr:[0,0,0],cam:[.055,.065,.10]}};
const bekle=ms=>new Promise(z=>setTimeout(z,ms));

export async function baslat({tuval,olay=new EventTarget(),kok='./',baslangic={p:[12.6,7.7,9.25],yon:90},kalite=null,durum:ilkDurum='gunduz'}){
	const yay=(a,d)=>olay.dispatchEvent(new CustomEvent(a,{detail:d}));
	const mobil=matchMedia?.('(pointer:coarse)')?.matches||/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);
	let oto=!kalite,kad=kalite??(mobil?'orta':'yuksek'),K=KADEME[kad],olcekPo=1,ISIK=ilkDurum;
	const r=new T.WebGLRenderer({canvas:tuval,antialias:true,powerPreference:'high-performance',stencil:false});
	r.toneMapping=T.CustomToneMapping;r.outputColorSpace=T.SRGBColorSpace;r.info.autoReset=false;r.setClearColor(0x000000,1);
	const sahne=new T.Scene();sahne.matrixWorldAutoUpdate=true;const kam=new T.PerspectiveCamera(65,1,.06,6000);kam.rotation.order='YXZ';
	const Y=yukleyiciKur(kok);yay('yukleme',{oran:.02,metin:'Saray planı açılıyor'});
	const S=await Y.json('data/sahne.json');
	const BIR0=new T.Vector3(1,1,1);const ortak={uT:{value:0},uProbda:{value:0},uDurum:{value:ISIK==='aksam'?1:0},uAlev:{value:.1},uIcte:{value:0},uGok:{value:new T.Vector3()},uGunes:{value:new T.Vector3(0,1,0)},uGunesR:{value:new T.Vector3()},uGokR:{value:new T.Vector3()},uBeyaz:{value:new T.Vector3(1,1,1)},uPozG:{value:1},uPozK:{value:1},uGozT:{value:new T.Matrix4()},uGozA:{value:new T.Vector3()},uGozB:{value:new T.Vector3()},uGozV:{value:0},uGur:{value:yuzeyDokusu()},uKal:{value:{dusuk:0,orta:1,yuksek:2}[kad]??1},uKutuT:{value:new T.Matrix4()},uOrtR:{value:BIR0},uIslak:{value:0}};
	const siyah2=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);siyah2.needsUpdate=true;const duzN=new T.DataTexture(new Uint8Array([128,128,190,255]),1,1);duzN.needsUpdate=true;
	// ---- odalar
	const BIR=new T.Vector3(1,1,1);
	function kazanc(q,d){const c=q.ortRenk?.[d];if(q.tur==='dis'||!c||!(Math.min(...c)>0))return BIR;const k=d==='aksam'?.5:.75,L=a=>a[0]*.2126+a[1]*.7152+a[2]*.0722,g=c.map(v=>T.MathUtils.clamp((L(c)/v)**k,.35,3.5)),n=L(c)/L(c.map((v,i)=>v*g[i]));return new T.Vector3(...g).multiplyScalar(n);}
	const beyaz=ortak.uBeyaz.value,beyazaGit=(o,h)=>{const b=o?o.beyaz[ISIK]:BIR;for(const a of 'xyz')beyaz[a]=Math.exp(Math.log(beyaz[a])*(1-h)+Math.log(b[a])*h);};
	const odalar=[],od={};
	for(const q of S.odalar){
		const m=new T.Matrix4(),kt={};if(q.yerel){m.fromArray(q.yerel.m);const k=q.yerel.kutu;kt.a=new T.Vector3(Math.min(k[0],k[3]),Math.min(k[1],k[4]),Math.min(k[2],k[5]));kt.b=new T.Vector3(Math.max(k[0],k[3]),Math.max(k[1],k[4]),Math.max(k[2],k[5]));}
		else{const k=q.kutu;kt.a=new T.Vector3(k[0],k[1],k[2]);kt.b=new T.Vector3(k[3],k[4],k[5]);}
		kt.m=m;kt.ters=m.clone().invert();
		let o=od[q.ad];if(o){o.kutular.push(kt);continue;}
		o=od[q.ad]={ortN:Object.fromEntries(['gunduz','aksam'].map(d=>{const c=q.ortRenk?.[d],l=c?c[0]*.2126+c[1]*.7152+c[2]*.0722:0;return [d,l>0?new T.Vector3(...c).divideScalar(l):BIR0];})),ad:q.ad,tur:q.tur||'ic',kutular:[kt],prob:q.prob,olcek:q.olcek||{gunduz:1,aksam:1},poz:q.tur==='dis'&&q.pozlama?{gunduz:q.pozlama.gunduz*.74,aksam:q.pozlama.aksam*.9}:q.pozlama?{gunduz:q.pozlama.gunduz*1.1*(q.pozlama.gunduz<3?1.1:Math.min(1.42,Math.max(1,(13/q.pozlama.gunduz)**.42))),aksam:q.pozlama.aksam*1.08}:{gunduz:1,aksam:1},beyaz:{gunduz:kazanc(q,'gunduz'),aksam:kazanc(q,'aksam')},grup:new T.Group(),yuklu:false,probHazir:false,faz:odalar.length*2.4};
		o.orta=new T.Vector3().addVectors(kt.a,kt.b).multiplyScalar(.5).applyMatrix4(m);o.yari=kt.a.distanceTo(kt.b)/2;if(!o.prob)o.prob=o.orta.toArray();
		o.u={uIslak:{value:/^(halvet|sicak|ilik)$/.test(q.ad)?.8:0},uOrtR:{value:BIR0},uOlcek:{value:1},uTitre:{value:1},uOrt:{value:.2},uProb:{value:null},uProbV:{value:0},uProbBoy:{value:128},uKutuT:{value:kt.ters},uKutuA:{value:kt.a},uKutuB:{value:kt.b},uProbL:{value:new T.Vector3(...o.prob).applyMatrix4(kt.ters)}};
		o.grup.name=q.ad;o.grup.matrixAutoUpdate=false;sahne.add(o.grup);odalar.push(o);
	}
	const isikUygula=()=>{ortak.uDurum.value=ISIK==='aksam'?1:0;const g=GOK[ISIK];for(const o of odalar){o.u.uOlcek.value=o.olcek[ISIK]??1;o.u.uOrtR.value=o.ortN[ISIK];o.u.uOrt.value=.42/Math.max(1e-3,o.poz[ISIK]??1);}ortak.uGok.value.set(...g.cam);ortak.uGokR.value.set(...g.r);ortak.uGunesR.value.set(...g.gr);const a=g.g[0]*Math.PI/180,e=g.g[1]*Math.PI/180;ortak.uGunes.value.set(Math.cos(a)*Math.cos(e),Math.sin(e),-Math.sin(a)*Math.cos(e));};isikUygula();
	// ---- doku ve malzeme
	const atlas=S.atlas.map(a=>({...a,u:{value:siyah2},yuk:null}));
	const kuy=[];let calisan=0;const sirala=()=>{while(calisan<4&&kuy.length){kuy.sort((a,b)=>a.o-b.o);const q=kuy.shift();calisan++;q.f().then(q.z,q.h).finally(()=>{calisan--;sirala();});}};
	const kuyrukla=(f,o=1)=>new Promise((z,h)=>{kuy.push({f,z,h,o});sirala();});
	const gonder=t=>{r.initTexture(t);t.image?.close?.();return t;};// GPU'ya gecince bellekteki kopyayi birak; baglam kopunca yeniden indirilir
	const beyaz1=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);beyaz1.needsUpdate=true;const oranD=()=>K.doku,mz={};
	const malz=ad=>{if(mz[ad])return mz[ad];const q=S.malzeme[ad]||{};const u={uRenk:{value:new T.Color().setRGB(...(q.renk||[1,1,1]).slice(0,3),T.LinearSRGBColorSpace)},uRough:{value:q.rough??.8},uMetal:{value:q.metal??0},uNstr:{value:q.nstr??1},uUvk:{value:q.uvk??1},uD:{value:null},uNR:{value:duzN},uUvk:{value:q.uvk??1},uMak:{value:q.mak??.3}};const sf=yuzeySinifi(ad);if(sf.sin)u.uSin={value:new T.Vector4(...sf.sin)};if(sf.tek)u.uTek={value:1};if(sf.kumas)u.uKum={value:1};if(sf.gec)u.uGec={value:1};if(q.h){u.uH={value:beyaz1};u.uHd={value:(q.hd??.015)/(q.um??2)};}
		const m=mz[ad]={q,u,soz:null};if(q.d){u.uD.value=siyah2;}return m;};
	async function malzDoku(ad,once){const m=malz(ad);if(m.soz)return m.soz;const {q,u}=m;return m.soz=Promise.all([q.h&&K.doku&&kad!=='dusuk'&&u.uH.value===beyaz1&&kuyrukla(()=>Y.doku(q.h,{oran:oranD(),aniso:2}),4).then(t=>{gonder(t);u.uH.value=t;}),q.d&&kuyrukla(()=>Y.doku(K.doku<1&&q.dm||q.d,{srgb:true,oran:K.doku<1&&q.dm?1:oranD(),aniso:K.aniso}),once?0:2).then(t=>{gonder(t);if(u.uD.value!==siyah2)u.uD.value.dispose();u.uD.value=t;}),q.nr&&kuyrukla(()=>Y.doku(K.doku<1&&q.nrm||q.nr,{oran:K.doku<1&&q.nrm?1:oranD(),aniso:K.aniso}),once?1:3).then(t=>{gonder(t);u.uNR.value=t;})]).catch(e=>console.warn('doku',ad,e.message));}
	const lmAl=async(i,d)=>Y.doku(atlas[i][d]??atlas[i].gunduz,{tekrar:false,mip:false,oran:K.lm,aniso:1});
	const atlasYukle=(i,once)=>{const a=atlas[i];if(!a)return Promise.resolve();return a.yuk??=(async()=>{const d=ISIK,t=await kuyrukla(()=>lmAl(i,d),once?0:1);if(d!==ISIK){t.dispose();a.yuk=null;return atlasYukle(i,once);}gonder(t);a.u.value=t;a.durum=d;})().catch(e=>{console.warn('ışık haritası',i,e.message);});};
	const top0=new T.DataTexture(new Uint8Array([118,102,76,255]),1,1);top0.colorSpace=T.SRGBColorSpace;top0.needsUpdate=true;const tu={uTop:{value:top0},uGurT:{value:top0}};let terasY=0;const terasDoku=()=>{if(terasY++)return;Y.doku('tex/teras_toprak_d.webp',{srgb:true}).then(t=>{tu.uTop.value=t;}).catch(()=>{});};
	const matc=new Map();let probN=null;
	function meshKur(o){
		let [oa,ma,tip]=(o.userData?.name||o.name).replace(/_\d+$/,'').split('|');const oda=od[oa];if(!oda)return null;if(oda.tur==='dis'&&S.esle?.[ma])ma=S.esle[ma];const m=malz(ma),q=m.q,t=q.tip||'opak';if(t==='alev')return null;
		const ge=o.geometry,isik=tip==='kose'?(ge.attributes._isikg?'kose':''):tip==='lm'?'lm':'';const at=oda._atlas,ic=oda.tur!=='dis';
		const key=[oa,ma,isik,at].join('|');let mt=matc.get(key);
		if(!mt){const def={DOKU:!!q.d&&t==='opak',KABART:!!q.nr&&t==='opak',PROB:ic,DIS:!ic,TERAS:oa==='d_teras'&&ma==='taszemin_dis'};if(def.TERAS)terasDoku();
			mt=malzemeKur(t,isik,def,{...ortak,...(ic?oda.u:{uOlcek:oda.u.uOlcek,uTitre:oda.u.uTitre,uOrt:oda.u.uOrt}),...m.u,...(def.TERAS?{uTop:tu.uTop,uGurT:ortak.uGur??tu.uGurT}:{}),uLM:atlas[at]?.u??{value:siyah2},uSaydam:{value:q.saydam??.3},uKandil:{value:ma==='camrenksiz'?1:0}});matc.set(key,mt);}
		const me=new T.Mesh(ge,mt);me.name=key;o.updateWorldMatrix(true,false);me.matrix.copy(o.matrixWorld);me.matrixAutoUpdate=false;me.matrixWorldNeedsUpdate=true;if(isik==='kose'&&!ge.attributes._isika)ge.setAttribute('_isika',ge.attributes._isikg);
		if(t==='kandilcam')me.renderOrder=10;if(t==='su')me.renderOrder=8;if(t==='golge')me.renderOrder=1;if(t==='cam')me.renderOrder=2;me.onBeforeRender=()=>{r.toneMappingExposure=oda.pozGor??poz;};oda.grup.add(me);return ma;
	}
	// ---- carpisma + bilgi + yerlesim
	const [cb,gorV,bl]=await Promise.all([Y.ikili(S.carp.url),Y.json('data/gor.json').catch(e=>{console.warn('gor.json yok, her sey cizilecek',e.message);return null;}),Y.json('data/bilgi.json').catch(()=>[])]);yay('yukleme',{oran:.14,metin:'Duvarlar örülüyor'});await bekle(0);
	const carp=carpismaKur(cb,S.carp),gorus=gorusKur(odalar,carp,gorV);const kisi=gezginKur(carp,baslangic.p,baslangic.yon??0);kisi.isinla(baslangic.p,baslangic.yon??0);
	const alev=alevKur(S.alev,ortak);if(alev){for(const c of alev.children)c.onBeforeRender=()=>{r.toneMappingExposure=poz;};sahne.add(alev);}
	if(S.pencere?.length){try{const M=await import('./huzme.js');const hz=M.huzmeKur(T,S.pencere,ortak);hz.traverse(o=>{o.frustumCulled=false;});sahne.add(hz);}catch(e){console.warn('ışık huzmesi yok:',e.message);}}
	const bilgi=bilgiKur(Array.isArray(bl)?bl.filter(b=>b.p):[],carp);if(bilgi)sahne.add(bilgi.nesne);let bilgiAcik=true;
	const su=suKur(r,sahne,ortak),isl=islemeKur(r);let gol=null;
	// ---- dis cevre
	let dis=null;const disG=new T.Group();disG.name='dis';sahne.add(disG);
	const gokYedek=new T.Mesh(new T.SphereGeometry(4000,24,12),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{a:ortak.uGokR,uBeyaz:ortak.uBeyaz},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'precision highp float;varying vec3 d;uniform vec3 a;void main(){float h=normalize(d).y;vec3 c=mix(vec3(dot(a,vec3(.4)))*1.7,a,smoothstep(-.02,.45,h));if(h<-.01)c=a*.35;gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));gokYedek.frustumCulled=false;gokYedek.renderOrder=-10;disG.add(gokYedek);
	const gokler=[];const disHazirla=g=>g.traverse(o=>{if(!o.isMesh&&!o.isPoints)return;if(/^(Gok|Gokyuzu|gok)/.test(o.name)||o.material?.side===T.BackSide)gokler.push(o);if(o.name==='Arazi'&&!o.material.userData.pus){const f=o.material.fragmentShader,k='gl_FragColor=vec4(c*E,1.);';if(f.includes(k)){o.material.userData.pus=1;o.material.uniforms.uGokR=ortak.uGokR;o.material.fragmentShader='uniform vec3 uGokR;'+f.replace(k,'gl_FragColor=vec4(mix(c*E,vec3(dot(uGokR,vec3(.3,.4,.3)))*vec3(.92,1.,1.12),1.-exp(-max(distance(vP,cameraPosition)-12.,0.)*.0006)),1.);');}}if(o.material?.uniforms){o.material.uniforms.uBeyaz=ortak.uBeyaz;o.material.needsUpdate=true;}const e=o.onBeforeRender;o.onBeforeRender=function(...a){r.toneMappingExposure=pozDis;e?.apply(this,a);};
		if(/^Gol/.test(o.name)&&!gol){gol=o;if(!su.yamala(o.material))o.material=su.m;o.updateWorldMatrix(true,false);o.userData.duzey=new T.Box3().setFromObject(o).max.y;}});
	const disYukle=async()=>{try{const M=await import(new URL('../dis.js',import.meta.url));dis=await M.disKur({THREE:T,yukle:Y,kalite:kad,ortak});await dis.isik?.(ISIK);disG.remove(gokYedek);disG.add(dis.grup);disHazirla(dis.grup);gokKup.hazir=false;P.gecersiz();}catch(e){console.warn('dış çevre yok:',e.stack||e);disHazirla(disG);}};
	// gol icin gokyuzu kubu
	const gokKup={rt:null,hazir:false};const gk=new T.CubeCamera(.5,6000,new T.WebGLCubeRenderTarget(8));gk.coordinateSystem=T.WebGLCoordinateSystem;gk.updateCoordinateSystem();
	function gokCek(){gokKup.rt??=new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});su.gok(null);const v=odalar.map(o=>o.grup.visible);for(const o of odalar)o.grup.visible=false;const g=gol?.visible;if(gol)gol.visible=false;const al=alev?.visible;if(alev)alev.visible=false;if(bilgi)bilgi.nesne.visible=false;const dv=disG.visible;disG.visible=true;gk.position.set(kam.position.x,Math.max(3,kam.position.y),kam.position.z);gk.updateMatrixWorld(true);ortak.uProbda.value=1;
		for(let i=0;i<6;i++){gokKup.rt.texture.generateMipmaps=i===5;r.setRenderTarget(gokKup.rt,i);r.clear();r.render(sahne,gk.children[i]);}r.setRenderTarget(null);ortak.uProbda.value=0;odalar.forEach((o,i)=>o.grup.visible=v[i]);if(gol)gol.visible=g;if(alev)alev.visible=al;disG.visible=dv;if(bilgi)bilgi.nesne.visible=bilgiAcik;su.gok(gokKup.rt.texture);gokKup.hazir=true;}
	// ---- gorunurluk
	function gorunum(o,p){const e=odalar.map(q=>q.grup.visible),ed=disG.visible;let di;
		const k=gorus.kume(o,p),k2=!o&&sonOda&&gorus.icinde(sonOda,p,2.5)?sonOda.gor:null;for(const q of odalar)q.grup.visible=k.has(q)||!!k2?.has(q);// esikte (hicbir kutuda degilken) son odanin kumesi de acik
		di=!o||o.disGor;disG.visible=di;return()=>{odalar.forEach((q,i)=>q.grup.visible=e[i]);disG.visible=ed;};}
	const P=probKur(r,sahne,ortak,o=>{const g=gorunum(o),b=bilgi?.nesne.visible;if(bilgi)bilgi.nesne.visible=false;if(gol)su.u.uAynaV.value=0;return()=>{g();if(bilgi)bilgi.nesne.visible=b;};});for(const o of odalar)o.u.uProb.value=P.siyah;
	// golgelendiricileri cizimden once derle: hem ekran hem prob (ton eslemesiz) surumu
	const probHedef=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,colorSpace:T.LinearSRGBColorSpace});
	async function derle(L){L=L.filter(g=>g.children.length&&g.userData.derli!==g.children.length);if(!L.length)return;const pc=r.getContext().getExtension('KHR_parallel_shader_compile'),dz=g=>pc?r.compileAsync(g,kam,sahne):r.compile(g,kam,sahne);const is=[];for(const g of L){g.userData.derli=g.children.length;const v=g.visible;g.visible=true;const e=r.getRenderTarget();r.setRenderTarget(null);is.push(dz(g));r.setRenderTarget(probHedef);is.push(dz(g));r.setRenderTarget(e);g.visible=v;}await Promise.race([Promise.all(is),bekle(8000)]);}
	// ---- dosya yukleme
	let topB=0,inen=0;for(const d of S.dosyalar)topB+=d.bayt||1;
	function dosyaYukle(d,once){return d.soz??=(async()=>{
		const g=await kuyrukla(()=>Y.glb(d.url),once?-1:1);const L=[];g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isMesh)L.push(o);});
		if(!d.ek)for(const o of d.odalar||[])if(od[o])od[o]._atlas=d.atlas;const ms=new Set();for(const o of L){const oa=(o.userData?.name||o.name).split('|')[0];if(od[oa]&&!d.ek)od[oa]._atlas??=d.atlas;const m=meshKur(o);if(m)ms.add(m);}
		const son=Promise.all([atlasYukle(d.atlas,once),...[...ms].map(m=>malzDoku(m,once))]);await derle((d.odalar||[]).map(o=>od[o]?.grup).filter(Boolean));if(once)await son;
		for(const o of d.odalar||[])if(od[o]){od[o].yuklu=true;}else console.warn('oda yok',o);son.then(()=>{for(const o of d.odalar||[])if(od[o]){od[o].tam=true;}});
		inen+=d.bayt||1;d.tamam=true;
	})().catch(e=>{console.error('dosya',d.url,e);d.soz=null;d.hata=(d.hata||0)+1;});}
	const uzak=(d,p)=>Math.min(...(d.odalar||[]).map(a=>od[a]?(od[a].tur==='dis'?14:Math.max(0,od[a].orta.distanceTo(p)-od[a].yari)):1e3));
	async function gerisi(){for(;;){const k=S.dosyalar.filter(d=>!d.soz&&(d.hata||0)<4);if(!k.length)return;k.sort((a,b)=>uzak(a,kisi.p)-uzak(b,kisi.p));await dosyaYukle(k[0],false);await bekle(30);}}
	const gerekli=p=>{v3.set(p[0],p[1]+1.65,p[2]);const o=gorus.bul(v3,.1),k=gorus.kume(o,v3);return S.dosyalar.filter(d=>(d.odalar||[]).some(a=>od[a]&&a.indexOf('-')<0&&(od[a]===o||k.has(od[a]))));};
	const v3=new T.Vector3();
	// ---- kalite
	const bo=new T.Vector2();let boyIs=true;const boyut=()=>{boyIs=true;}; // tuval boyu degisince icerik silinir: hep cizimden hemen once yapilir
	function boyutla(){boyIs=false;const w=Math.max(2,tuval.clientWidth),h=Math.max(2,tuval.clientHeight);r.setPixelRatio(Math.min(devicePixelRatio||1,K.po)*olcekPo);r.setSize(w,h,false);kam.aspect=w/h;kam.fov=T.MathUtils.clamp(2*Math.atan(Math.tan(37*Math.PI/180)/kam.aspect)*180/Math.PI,56,84);kam.updateProjectionMatrix();if(bilgi)bilgi.m.uniforms.uB.value=19*r.getPixelRatio();if(!K.isi)isl.sil();}
	const ro=new ResizeObserver(()=>boyut());ro.observe(tuval);
	function kaliteUygula(a){const es=K;kad=a;K=KADEME[a];ortak.uKal.value={dusuk:0,orta:1,yuksek:2}[a];P.ayar(K.prob,K.probN);su.boy(K.ayna);boyut();dis?.kalite?.(a);yay('kalite',{ad:a});
		if(es&&es!==K&&(es.doku!==K.doku||es.aniso!==K.aniso)){for(const ad in mz)if(mz[ad].soz){const m=mz[ad],e=[m.u.uD.value,m.u.uNR.value];m.soz=null;malzDoku(ad,false).then(()=>{for(const [i,t] of e.entries())if(t&&t!==siyah2&&t!==duzN&&t!==(i?m.u.uNR.value:m.u.uD.value))t.dispose();});}}}
	// ---- girdi
	let sonOda=null,dY=0,dX=0,joy=[0,0],jkos=false,son=performance.now(),dur=false,kare=0,ks=0,sf=0,oda=null,odaAd=null,poz=1,pozDis=1,kar=0,karH=0,fps=0,hazir=false,yavas=0,kayip=false,tik=0,sonCagri={cagri:0,ucgen:0};
	const G=girdiKur(tuval,{bak:(x,y,h)=>{dX+=x*h;dY+=y*h;},tus:()=>{},sec:(cx,cy)=>{if(!bilgi||!bilgiAcik)return;const b=tuval.getBoundingClientRect(),s=bilgi.sec(kam,(cx-b.left)/b.width*2-1,1-(cy-b.top)/b.height*2,b.width,b.height);if(s)yay('bilgi',{k:s.k});}});
	const kararma=async h=>{karH=h;const t=performance.now();while(Math.abs(kar-karH)>.02&&performance.now()-t<500)await bekle(16);kar=karH=h;};
	const frus=new T.Frustum(),fm=new T.Matrix4(),oncekiP=new T.Vector3();
	let ilkCiz=false;let golZ=-1e9;const gd=new T.Vector3();
	function golAra(simdi){for(let i=0;i<4;i++){gd.set(Math.random()*2-1,0,.5).unproject(kam).sub(kam.position);gd.y=0;gd.normalize();gd.y=-(.004+Math.random()**2*.35);gd.normalize();const uz=kam.position.y/-gd.y;if(uz<4)continue;const h=carp.isin(kam.position,gd,Math.min(uz,3000));if(!h||h.distance>uz-.3){golZ=simdi;return;}}}
	function golGorunur(simdi){if(!gol||!disG.visible)return false;golAra(simdi);if(simdi-golZ>1800)return false;fm.multiplyMatrices(kam.projectionMatrix,kam.matrixWorldInverse);frus.setFromProjectionMatrix(fm);gol.geometry.boundingSphere??gol.geometry.computeBoundingSphere();return frus.intersectsObject(gol);}
	function dongu(simdi){
		requestAnimationFrame(dongu);if(kayip||dur||!ilkCiz){son=simdi;return;}// yukleme perdesi acikken bosuna cizme
		if(boyIs)boyutla();
		const ham=Math.max(0,(simdi-son)/1000),dt=Math.min(.1,Math.max(1e-3,ham));son=simdi;const b=G.basili;
		if(hazir){let gx=joy[0]+(b.has('r')?1:0)-(b.has('l')?1:0),gy=joy[1]+(b.has('i')?1:0)-(b.has('g')?1:0);kisi.gx=T.MathUtils.clamp(gx,-1,1);kisi.gy=T.MathUtils.clamp(gy,-1,1);kisi.kos=jkos||b.has('k');dX+=((b.has('dr')?1:0)-(b.has('dl')?1:0))*dt*520;
			const y=1-Math.exp(-dt*26),ax=dX*y,ay=dY*y;dX-=ax;dY-=ay;const du=kam.fov/65*.0032;kisi.yaw-=ax*du;kisi.pitch=T.MathUtils.clamp(kisi.pitch-ay*du,-1.35,1.35);kisi.guncelle(Math.min(.25,Math.max(1e-3,ham)));}
		kisi.kamera(kam);kam.updateMatrixWorld();ortak.uT.value=(ortak.uT.value+dt)%3600;const t=ortak.uT.value;
		const o=gorus.bul(kam.position,0)||(oda&&gorus.icinde(oda,kam.position,.35)?oda:null);if(o!==oda||odaAd===null){oda=o;const a=o?.ad??'dis';if(a!==odaAd){odaAd=a;yay('oda',{ad:a});}}
		if(oda){oda.sonGorus=simdi;sonOda=oda;}
		gorus.canli(kam,oda,8);
		// pozlama: odaya gozun alismasi
		const dp=(od.d_bs??odalar.find(q=>q.tur==='dis'))?.poz[ISIK]??1,hp=oda?oda.poz[ISIK]:dp,h=1-Math.exp(-dt*2.2);if(!hazir||poz===1&&kare<3)poz=hp;poz=Math.exp(Math.log(poz)+(Math.log(hp)-Math.log(poz))*h);beyazaGit(oda,hazir?h:1);ortak.uPozG.value=poz;{const w=ham*8;kar+=T.MathUtils.clamp(karH-kar,-w,w);}const kk=Math.max(0,1-kar*1.02);
		const pd=oda?Math.exp(Math.log(poz)+(Math.log(dp)-Math.log(poz))*.72):poz;pozDis=pd*kk;ortak.uAlev.value=.42/poz;ortak.uIcte.value=oda?1:0;const ak=ISIK==='aksam'?1:.3;
		for(const q of odalar){const f=q.faz;q.u.uTitre.value=q.tur==='dis'?1:1+ak*(.022*Math.sin(t*7.3+f)+.016*Math.sin(t*12.7+f*2.1)+.012*Math.sin(t*23.1+f*.7));q.pozGor=(q.tur==='dis'?pd:q===oda||!oda&&0?poz:Math.exp(Math.log(poz)+(Math.log(q.poz[ISIK]||1)-Math.log(poz))*.35))*kk;}
		const pz=poz;poz*=kk;ortak.uPozK.value=poz;ortak.uGozV.value=oda?1:0;if(oda){const k=oda.kutular[0];ortak.uGozT.value=k.ters;ortak.uGozA.value=k.a;ortak.uGozB.value=k.b;}
		gorunum(oda,kam.position);if(bilgi){bilgi.nesne.visible=bilgiAcik;if(bilgiAcik)bilgi.guncelle(kam,dt,t);}
		r.info.reset();
		// problar: once icinde bulunulan oda, sonra gorunenler
		if(oda)P.iste(oda,true);else for(const q of gorus.ic)if(q.orta.distanceTo(kam.position)<9)P.iste(q);
		if(oda&&oda.probHazir&&!P.mesgul){let en=null,eu=1e9;for(const q of oda.gor)if(q.tur!=='dis'&&!q.probHazir&&q.yuklu){const u=q.orta.distanceTo(kam.position)-q.yari;if(u<7&&u<eu){eu=u;en=q;}}if(en)P.iste(en);}
		const pa=P.adim(dt,simdi);
		dis?.guncelle?.(kam,t);
		if(gol&&disG.visible){if(!gokKup.hazir&&dis&&!su.yamali)gokCek();if(oda&&oda.ad!=='kayikhane')su.u.uAynaV.value=0;else if(K.ayna&&!pa&&golGorunur(simdi)&&(kare%(kad==='yuksek'?1:2)===0)){gorunum(oda,kam.position);su.ayna(kam,gol,()=>{if(bilgi)bilgi.nesne.visible=false;ortak.uProbda.value=1;for(const g of gokler)g.visible=false;},()=>{if(bilgi)bilgi.nesne.visible=bilgiAcik;ortak.uProbda.value=0;for(const g of gokler)g.visible=true;});}}
		if(K.isi)isl.render(sahne,kam);else{r.setRenderTarget(null);r.render(sahne,kam);}
		sonCagri={cagri:r.info.render.calls,ucgen:r.info.render.triangles};poz=pz;kare++;ks++;sf+=ham;
		if(sf>=1){fps=ks/sf;ks=0;sf=0;yay('kare',{fps});if(hazir&&oto&&!document.hidden){tik++;if(tik>4){if(fps<27)yavas++;else yavas=Math.max(0,yavas-1);if(yavas>=3){yavas=0;tik=0;if(olcekPo>.8){olcekPo*=.85;boyut();}else if(kad!=='dusuk'){olcekPo=1;kaliteUygula(kad==='yuksek'?'orta':'dusuk');}else if(olcekPo>.55){olcekPo*=.85;boyut();}}}}}
	}
	tuval.addEventListener('webglcontextlost',e=>{e.preventDefault();kayip=true;yay('kayip',{});});
	tuval.addEventListener('webglcontextrestored',()=>{P.bosalt();kar=karH=1;const geri=[];for(const ad in mz){const m=mz[ad];if(!m.soz)continue;m.soz=null;if(m.q.d)m.u.uD.value=siyah2;m.u.uNR.value=duzN;if(m.u.uH)m.u.uH.value=beyaz1;geri.push(malzDoku(ad,false));}atlas.forEach((a,i)=>{if(a.yuk){a.yuk=null;a.u.value=siyah2;geri.push(atlasYukle(i,true));}});Promise.race([Promise.all(geri),bekle(12000)]).then(()=>{P.gecersiz();karH=0;yay('geldi',{});});gokKup.rt=null;gokKup.hazir=false;su.gok(null);su.boy(K.ayna);isl.sil();kayip=false;});
	// ---- haritadan gitme: en yakin basilabilir nokta
	const e3=new T.Vector3(),d3=new T.Vector3();let gitS=0;
	function inebilir(x,z,yakinY=kisi.p.y){
		let en=null,ep=1e9;const ust=yakinY===null,bak=(a,b,r)=>{if(r*1.2>=ep)return;const L=carp.katlar(a,b);for(const y of L){if(y<-.5)continue;e3.set(a,y+1.65,b);const ic=gorus.bul(e3,.05);let pu=(ust?Math.min(L[0]-y,12)*.3+(ic?3:0):Math.min(Math.abs(y-yakinY),12)*2)+r*1.2;
			if(!ic&&gorus.ic.some(o=>o.kutular.some(k=>{d3.set(a,0,b).applyMatrix4(k.ters);const c=k.a,q=k.b;return d3.x>c.x-.6&&d3.x<q.x+.6&&d3.z>c.z-.6&&d3.z<q.z+.6&&y-(k.m.elements[13]+q.y)>-1.2;})))pu+=16;// dam ya da duvar ustu
			if(pu>=ep)continue;e3.set(a,y,b);if(!carp.bos(e3)||carp.alan(a,y,b)<16)continue;ep=pu;en=[a,y,b];}};
		bak(x,z,0);for(const r of[.3,.6,.9,1.2,1.5]){const n=r<.5?6:r<1?10:14;for(let i=0;i<n;i++){const f=(i+r)*2*Math.PI/n;bak(x+Math.cos(f)*r,z+Math.sin(f)*r,r);}}
		for(const r of[2,2.6,3.3,4]){if(en&&ep<8)break;for(let i=0;i<16;i++){const f=(i+r)*Math.PI/8;bak(x+Math.cos(f)*r,z+Math.sin(f)*r,r);}}
		for(let r=5.5;r<=25&&!en;r*=1.25)for(let i=0;i<20;i++){const f=(i+r)*Math.PI/10;bak(x+Math.cos(f)*r,z+Math.sin(f)*r,r);}// gol: en yakin kiyi
		return en;}
	const odaBul=p=>gorus.bul(e3.set(p[0],p[1]+1.2,p[2]),.05)?.ad??null;
	// iki nokta arasi goz ve bel hizasinda acik mi
	function acikYol(q){for(const h of[1.55,.75]){e3.copy(kisi.p);e3.y+=h;d3.set(q[0],q[1]+h,q[2]).sub(e3);const u=d3.length();if(u<.05)continue;d3.divideScalar(u);const y=new T.Vector3(-d3.z,0,d3.x).multiplyScalar(.22);for(const s of[-1,1]){const o=e3.clone().addScaledVector(y,s);if(carp.isin(o,d3,u))return false;}}return true;}
	const motor={
		inebilir,odaBul,
		// ekrandaki noktanin altindaki yer; duvara dokunulursa duvarin onu
		nokta(cx,cy){const q=tuval.getBoundingClientRect();d3.set((cx-q.left)/q.width*2-1,1-(cy-q.top)/q.height*2,.5).unproject(kam).sub(kam.position).normalize();const h=carp.isin(kam.position,d3,40);if(!h)return null;const n=h.face.normal,o=h.point.clone();if(Math.abs(n.y)<.7){const y=n.x*d3.x+n.z*d3.z>0?-1:1;o.x+=n.x*y*.6;o.z+=n.z*y*.6;}return o.toArray();},
		gez(x,y){joy=[T.MathUtils.clamp(x,-1,1),T.MathUtils.clamp(y,-1,1)];},bak(x,y){dX+=x;dY+=y;},kos(b){jkos=!!b;},
		async git({p,yon,akis}){const sira=++gitS;await Promise.all(gerekli(p).map(d=>dosyaYukle(d,true)));if(sira!==gitS)return;if(akis&&hazir){const u=Math.hypot(p[0]-kisi.p.x,p[2]-kisi.p.z);if(u<16&&Math.abs(p[1]-kisi.p.y)<1.6&&acikYol(p)){dX=dY=0;const sz=kisi.suzul(p,yon,T.MathUtils.clamp(.45+u*.11,.5,1.9)),bu=kisi.suz;await Promise.race([sz,bekle(4000)]);if(bu&&kisi.suz===bu)kisi.isinla(p,yon);return;}}await kararma(1);kisi.isinla(p,yon);dX=dY=0;const o=gorus.bul(v3.set(p[0],p[1]+1.65,p[2]),0);if(o){P.iste(o,true);const t=performance.now();while(!o.probHazir&&performance.now()-t<160)await bekle(30);}poz=(o?o.poz:od.d_bs?.poz??{})[ISIK]??poz;beyazaGit(o,1);await kararma(0);},
		async isik(d){if(d===ISIK||!GOK[d])return;const yn=await Promise.all(atlas.map(async(a,i)=>a.yuk?lmAl(i,d).catch(()=>null):null));await kararma(1);ISIK=d;yn.forEach((t,i)=>{if(!t)return;const e=atlas[i].u.value;atlas[i].u.value=gonder(t);atlas[i].durum=d;if(e!==siyah2)e.dispose();});
			// gecis surerken eski isikla yuklenmis haritalar kalmasin
			await Promise.all(atlas.map(async(a,i)=>{if(!a.durum||a.durum===d)return;const t=await lmAl(i,d).catch(()=>null);if(!t)return;if(ISIK!==d||a.durum===d){t.dispose();return;}const e=a.u.value;a.u.value=gonder(t);a.durum=d;if(e!==siyah2)e.dispose();}));isikUygula();await Promise.race([dis?.isik?.(d),bekle(200)]);gokKup.hazir=false;P.gecersiz();poz=oda?oda.poz[d]:od.d_bs?.poz[d]??poz;beyazaGit(oda,1);if(oda){const t=performance.now();while(!oda.probHazir&&performance.now()-t<160)await bekle(30);}await kararma(0);},
		kalite(a){if(a==='oto'){oto=true;return;}if(!KADEME[a])return;oto=false;olcekPo=1;kaliteUygula(a);},
		duraklat(b){dur=!!b;},bilgiGoster(b){bilgiAcik=!!b;},kilitle(){G.kilitle();},hassasiyet(f){G.hassasiyet(f);},
		durum:()=>({beyaz:beyaz.toArray(),p:kisi.p.toArray(),yon:((-kisi.yaw*180/Math.PI)%360+360)%360,egim:kisi.pitch,oda:odaAd,fps,...sonCagri,kalite:kad,isik:ISIK,poz,prob:odalar.filter(o=>o.probHazir).length,gorunen:odalar.filter(o=>o.grup.visible).map(o=>o.ad),dosya:S.dosyalar.filter(d=>d.tamam).length+'/'+S.dosyalar.length,gorusHazir:gorus.hazir,bellek:{...r.info.memory},program:r.info.programs?.length}),
		_:{T,r,sahne,kam,odalar,od,kisi,carp,gorus,P,su,ortak,atlas,get dis(){return dis;},egim(a){kisi.pitch=a;},adim(n,dt=1/60){for(let i=0;i<n;i++)kisi.guncelle(dt);}}
	};
	// ---- ilk acilis
	P.ayar(K.prob,K.probN);su.boy(K.ayna);boyut();requestAnimationFrame(dongu);
	(async()=>{
		const ilk=gerekli(baslangic.p);if(!ilk.length)ilk.push([...S.dosyalar].sort((a,b)=>uzak(a,kisi.p)-uzak(b,kisi.p))[0]);let bt=0;const dp=disYukle();
		yay('yukleme',{oran:.2,metin:'Taşlar ve çiniler geliyor'});await Promise.all([...ilk.map(d=>dosyaYukle(d,true).then(()=>yay('yukleme',{oran:.2+.6*(++bt/ilk.length),metin:'Işık içeri giriyor'}))),Promise.race([dp,bekle(15000)])]);
		ilkCiz=true;await bekle(60);const o=gorus.bul(kam.position,0);if(o){P.iste(o,true);const t=performance.now();while(!o.probHazir&&performance.now()-t<5000)await bekle(30);}
		yay('yukleme',{oran:1,metin:'Hazır'});hazir=true;yay('hazir',{});await gerisi();P.gecersiz();
	})();
	return motor;
}
