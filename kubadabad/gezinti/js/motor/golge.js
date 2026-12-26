// Ortak golgeleyici parcalari ve malzemeler
import * as T from '../../vendor/three.module.js';

// Blender'daki AgX + orta-yuksek kontrast gorunumu
T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`
uniform vec3 uBeyaz;
vec3 CustomToneMapping( vec3 color ){
	if(uBeyaz.g>0.)color*=uBeyaz;// gozun beyaz uyumu
	const mat3 I=mat3(vec3(.856627153315983,.137318972929847,.11189821299995),vec3(.0951212405381588,.761241990602591,.0767994186031903),vec3(.0482516061458583,.101439036467562,.811302368396859));
	const mat3 O=mat3(vec3(1.1271005818144368,-.1413297634984383,-.14132976349843826),vec3(-.11060664309660323,1.157823702216272,-.11060664309660294),vec3(-.016493938717834573,-.016493938717834257,1.2519364065950405));
	color*=toneMappingExposure;
	color=I*(LINEAR_SRGB_TO_LINEAR_REC2020*color);
	color=clamp((log2(max(color,1e-10))+12.47393)/16.5,0.,1.);
	color=agxDefaultContrastApprox(color);
	color=pow(max(color,0.),vec3(1.22));
	float l=dot(color,vec3(.2126,.7152,.0722));color=max(l+(color-l)*1.14,0.);
	color=O*color;
	color=LINEAR_REC2020_TO_LINEAR_SRGB*pow(max(vec3(0.),color),vec3(2.2));
	return clamp(color,0.,1.);
}`);

// 256'lik dikissiz yuzey dokusu: RG = mala dalgasi normali, B = benek, A = kilcal catlak
export function yuzeyDokusu(){
	const n=256,d=new Uint8Array(n*n*4);let s=9871;const r=()=>(s=s*16807%2147483647)/2147483647,yum=t=>t*t*(3-2*t);
	const ekle=(D,px,py,g)=>{const G=Float32Array.from({length:px*py},r);for(let y=0;y<n;y++){const v=y/n*py,j=v|0,b=yum(v-j),j1=(j+1)%py;for(let x=0;x<n;x++){const u=x/n*px,i=u|0,a=yum(u-i),i1=(i+1)%px;D[y*n+x]+=g*((G[j*px+i]*(1-a)+G[j*px+i1]*a)*(1-b)+(G[j1*px+i]*(1-a)+G[j1*px+i1]*a)*b);}}};
	const mala=new Float32Array(n*n),ben=new Float32Array(n*n);ekle(mala,5,11,.55);ekle(mala,14,6,.45);ekle(mala,23,31,.16);ekle(mala,64,48,.05);ekle(mala,120,110,.022);
	ekle(ben,4,4,.42);ekle(ben,9,9,.27);ekle(ben,21,21,.16);ekle(ben,50,50,.10);ekle(ben,120,120,.06);
	const H=6,N=Array.from({length:H*H},()=>[r(),r()]);
	for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,X=(x+1)%n,Y=(y+1)%n,gx=(mala[k]-mala[y*n+X])*9,gy=(mala[k]-mala[Y*n+x])*9;
		const wx=x/n*H+(ben[k]-.5)*1.5,wy=y/n*H+(mala[k]-.6)*1.1;let a=9,b=9;const cx=Math.floor(wx),cy=Math.floor(wy);for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const t=N[((cy+j)%H+H)%H*H+((cx+i)%H+H)%H],u=Math.hypot(cx+i+t[0]-wx,cy+j+t[1]-wy);if(u<a){b=a;a=u;}else if(u<b)b=u;}
		const c=Math.max(0,1-(b-a)/.030)*Math.min(1,Math.max(0,(ben[k]-.56)*9)),q=v=>Math.max(0,Math.min(255,v));
		d[k*4]=q(128+gx*127);d[k*4+1]=q(128+gy*127);d[k*4+2]=q(((ben[k]-.505)*1.75+.5)*255);d[k*4+3]=c*255;}
	const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;
}
// malzeme adindan yuzey sinifi: [mala kabartisi, catlak, renk degisimi, duvar dibi/zemin izi]
export function yuzeySinifi(ad){
	if(/^(siva|dissiva|alci|tepe)/.test(ad))return{sin:[.17,.34,.8,.9],tek:true};
	if(/^(kesme|moloz|istinat|mermer|tekne)/.test(ad))return{sin:[.05,.15,.8,.8]};
	if(/^(taszemin|tugla|tonoz|kiremit|dam)/.test(ad))return{sin:[.05,.1,.8,.9]};
	if(/^(ahsap|ceviz|kapi|dolap|kafes)/.test(ad))return{sin:[0,0,.45,.35]};
	if(/^(hali|kilim|minder|perde|yastik|kumas|ortu|yorgan|dosek|sedir)/.test(ad))return{kumas:true,gec:/^perde|^ortu/.test(ad)};
	return{};
}
const ON=`precision highp float;
uniform float uT;uniform float uProbda;uniform float uDurum;`;
const KUTU=`
#ifdef PROB
uniform samplerCube uProb;uniform float uProbV;uniform float uProbBoy;uniform mat4 uKutuT;uniform vec3 uKutuA;uniform vec3 uKutuB;uniform vec3 uProbL;
vec3 kutuYon(vec3 p,vec3 r){// kutuya izdusum
	mat3 m=mat3(uKutuT);vec3 pl=(uKutuT*vec4(p,1.)).xyz;pl=clamp(pl,uKutuA+.02,uKutuB-.02);vec3 d=m*r;d+=vec3(equal(d,vec3(0.)))*1e-5;
	vec3 a=(uKutuA-pl)/d,b=(uKutuB-pl)/d;vec3 mx=max(a,b);float t=min(min(mx.x,mx.y),mx.z);
	return (pl+d*t-uProbL)*m; // yerel->dunya (dik matris)
}
vec3 yansi(vec3 p,vec3 r,float ruh){float al=ruh*ruh;return min(textureLod(uProb,kutuYon(p,r),log2(1.+uProbBoy*.9*al)).rgb,vec3(24.));}
#endif
vec2 cevreBRDF(float r,float nv){vec4 q=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return vec2(-1.04,1.04)*a+q.zw;}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}`;
const TEPE=ON+`
uniform float uUvk;varying vec3 vP;varying vec3 vN;varying vec2 vUv;
#ifdef KOSE
attribute vec4 _isikg;attribute vec4 _isika;varying vec3 vE;
#endif
#ifdef LM
attribute vec2 uv1;varying vec2 vUv1;
#endif
void main(){
	vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;vUv=uv*uUvk;
	#ifdef KOSE
	vE=mix(_isikg.rgb,_isika.rgb,uDurum);vE*=vE;
	#endif
	#ifdef LM
	vUv1=uv1;
	#endif
	gl_Position=projectionMatrix*viewMatrix*w;
}`;
const PARCA=ON+KUTU+`
varying vec3 vP;varying vec3 vN;varying vec2 vUv;
#ifdef KOSE
varying vec3 vE;
#endif
#ifdef LM
uniform sampler2D uLM;varying vec2 vUv1;
#endif
#ifdef DOKU
uniform sampler2D uD;
#endif
#ifdef TERAS
uniform sampler2D uTop;uniform sampler2D uGurT;
#endif
#ifdef KABART
uniform sampler2D uNR;uniform float uNstr;
#endif
#ifdef ROLYEF
uniform sampler2D uH;uniform float uHd;
#endif
#ifdef YUZEY
uniform sampler2D uGur;uniform vec4 uSin;uniform float uMak;uniform float uIslak;
#endif
uniform float uUvk;uniform float uKal;uniform vec3 uOrtR;uniform vec3 uGokR;
#ifndef PROB
uniform mat4 uKutuT;
#endif
uniform vec3 uRenk;uniform float uRough;uniform float uMetal;uniform float uOlcek;uniform float uTitre;uniform float uOrt;uniform vec3 uGunes;uniform mat4 uGozT;uniform vec3 uGozA;uniform vec3 uGozB;uniform float uGozV;uniform float uPozK;
void main(){
	vec3 V=cameraPosition-vP;float uz=length(V);V/=uz;vec3 Ng=normalize(vN);if(dot(Ng,V)<0.)Ng=-Ng;
	vec2 uv=vUv;vec2 s0=dFdx(uv),s1=dFdy(uv);vec3 Tn=vec3(0.),Bn=vec3(0.);float kov=1.,golge=1.;
	#ifdef KABART
	vec3 q0=dFdx(vP),q1=dFdy(vP);vec3 q1p=cross(q1,Ng),q0p=cross(Ng,q0);Tn=q1p*s0.x+q0p*s1.x;Bn=q1p*s0.y+q0p*s1.y;float de=max(dot(Tn,Tn),dot(Bn,Bn));float o=de==0.?0.:inversesqrt(de);Tn*=o;Bn*=o;
	#endif
	#ifdef ROLYEF
	float rk=(1.-smoothstep(uKal>1.5?6.:3.,uKal>1.5?13.:6.5,uz))*step(.5,uKal)*(1.-uProbda);
	if(rk>.01){
		vec3 vt=vec3(dot(V,Tn),dot(V,Bn),max(dot(V,Ng),.18));vec2 kay=-vt.xy/vt.z*uHd*rk;float ns=uKal>1.5?mix(20.,9.,vt.z):mix(11.,6.,vt.z);float ad=1./ns,z=1.,ez=1.,h=textureGrad(uH,uv,s0,s1).r,eh=h;vec2 p=uv;
		for(int i=0;i<20;i++){if(h>=z||float(i)>=ns)break;ez=z;eh=h;z-=ad;p+=kay*ad;h=textureGrad(uH,p,s0,s1).r;}
		float a1=max(h-z,0.),b1=max(ez-eh,0.),w=(a1+b1)>1e-5?a1/(a1+b1):0.;p-=kay*ad*w;z+=ad*w;uv=p;kov=mix(1.,.55+.45*smoothstep(.0,.85,z),rk);
		#ifdef DIS
		if(uDurum<.5&&uKal>1.5){vec3 gt=vec3(dot(uGunes,Tn),dot(uGunes,Bn),dot(uGunes,Ng));if(gt.z>.05){vec2 gk=gt.xy/max(gt.z,.15)*uHd*(1.-z);float en=0.;for(int i=1;i<=5;i++){float t=float(i)/5.;en=max(en,(textureGrad(uH,uv+gk*t,s0,s1).r-(z+(1.-z)*t))*(1.2-t*.5));}golge=1.-smoothstep(.02,.22,en)*.6*rk;}}
		#endif
	}
	#endif
	vec3 alb=uRenk;
	#ifdef DOKU
	alb*=textureGrad(uD,uv,s0,s1).rgb;
	#ifdef TERAS
	float tpk=0.;vec2 tq=vP.xz,tx=dFdx(tq),ty=dFdy(tq);if(vP.x>49.&&vP.y>6.8){float nz=textureGrad(uGurT,tq*.11,tx*.11,ty*.11).r*.6+textureGrad(uGurT,tq*.43,tx*.43,ty*.43).g*.4;
	float kn=min(tq.y-9.5,tq.x-53.5)+(nz-.5)*3.4;tpk=smoothstep(-.15,.35,kn);
	vec3 tk=textureGrad(uTop,tq*.31,tx*.31,ty*.31).rgb;tk=mix(tk,textureGrad(uTop,tq.yx*.083,tx.yx*.083,ty.yx*.083).rgb,.4)*(.72+.56*nz);alb=mix(alb,tk,tpk);}
	#endif
	#endif
	vec3 N=Ng;float ruh=uRough;vec2 xy=vec2(0.);
	#ifdef KABART
	vec3 q=textureGrad(uNR,uv,s0,s1).xyz;ruh=q.z;xy=(q.xy*2.-1.)*uNstr*mix(1.,.12,smoothstep(5.,24.,uz));
	#ifdef TERAS
	ruh=mix(ruh,.97,tpk);xy*=1.-.75*tpk;
	#endif
	#endif
	#ifdef YUZEY
	// ---- islemsel katman: oda eksenlerinde dunya olcegi (metre)
	vec3 yl=(uKutuT*vec4(vP,1.)).xyz,yn=mat3(uKutuT)*Ng,an=abs(yn);bool yatay=an.y>.7;vec2 w=yatay?yl.xz:(an.x>an.z?yl.zy:yl.xy);
	
	#ifdef PROB
	float sz=uSin.z*(yatay?.7:.35),sx=uSin.x*.45;vec4 g1=texture2D(uGur,w*.47),g2=texture2D(uGur,w*(yatay?vec2(.11):vec2(.23,.17))+.37);
	#else
	float sz=uSin.z,sx=uSin.x;vec4 g1=texture2D(uGur,w*.31),g2=texture2D(uGur,w*(yatay?vec2(.067):vec2(.093,.041))+.37);
	#endif
	float bk=g1.b,mk=g2.b,ince=texture2D(uGur,w*1.7+.11).b;
	#ifdef TEKRARSIZ
	if(uKal>.5){vec2 u2=mat2(.8,.6,-.6,.8)*uv*.73+.41;alb=mix(alb,uRenk*textureGrad(uD,u2,s0,s1).rgb,smoothstep(.36,.64,mk));}
	#endif
	
	#ifdef PROB
	float ton=(mk-.5)*(yatay?.30:.16)+(bk-.5)*(yatay?.18:.12)+(ince-.5)*.10;alb*=1.+sz*ton;alb*=mix(vec3(1.),vec3(1.02,.998,.965),sz*smoothstep(.45,.8,mk)*.5);
	#else
	float ton=(mk-.5)*.34+(bk-.5)*.20+(ince-.5)*.10;alb*=1.+sz*ton;alb*=mix(vec3(1.),vec3(1.05,.995,.90),sz*smoothstep(.45,.8,mk)*.5);
	#endif
	
	ruh=clamp(ruh+(bk-.5)*.16*sz,.05,1.);
	#ifdef DIS
	{float v=yatay?bk:texture2D(uGur,vec2(w.x*.36,w.y*.065)).b;alb*=1.+uMak*((mk-.5)*.42+(v-.5)*.40);alb*=mix(vec3(1.),vec3(1.06,1.,.90),uMak*smoothstep(.45,.75,bk));}
	#endif
	float cat=g1.a*uSin.y*(1.-smoothstep(3.,11.,uz));alb*=1.-.42*cat;kov*=1.-.25*cat;// kilcal catlak
	vec2 ml=(g1.xy*2.-1.)*sx*(1.-smoothstep(9.,30.,uz)*.7);// mala izi
	vec3 ex=yatay?vec3(1.,0.,0.):(an.x>an.z?vec3(0.,0.,1.):vec3(1.,0.,0.)),ey=yatay?vec3(0.,0.,1.):vec3(0.,1.,0.);
	#ifdef PROB
	float yk=yl.y-uKutuA.y;vec2 kn=min(yl.xz-uKutuA.xz,uKutuB.xz-yl.xz);float dv=max(min(kn.x,kn.y),0.);
	if(yatay&&yn.y>0.&&yk<.6){// zemin: ortasi yurunmekten parlak, duvar dibi tozlu
		float dip=1.-smoothstep(.0,.55,dv+(bk-.5)*.35);alb*=mix(vec3(1.),vec3(.80,.77,.71),dip*uSin.w);ruh=mix(ruh,min(ruh+.18,1.),dip*uSin.w);float yol=smoothstep(.5,1.6,dv)*smoothstep(.35,.75,mk+.12);ruh*=1.-.20*yol*uSin.w;
		if(uIslak>0.){float su=smoothstep(.44,.66,bk*.45+mk*.55+.06)*uIslak;alb*=mix(1.,.62,su);ruh=mix(ruh,.09,su);xy*=1.-.8*su;}
	}else if(!yatay&&uSin.w>0.){// duvar dibi: nem ve surtunme izi
		float dip=1.-smoothstep(.0,.60,yk+(bk-.5)*.55+(ince-.5)*.12);alb*=mix(vec3(1.),vec3(.74,.70,.62),dip*uSin.w*.85);float el=(1.-smoothstep(.0,.55,abs(yk-1.05+(mk-.5)*.4)))*.5;alb*=mix(vec3(1.),vec3(.93,.90,.85),el*uSin.w);ruh=clamp(ruh-el*.10*uSin.w,.05,1.);
		alb*=1.-.10*(1.-smoothstep(.0,.30,min(max(kn.x,0.)+an.x,max(kn.y,0.)+an.z)))*uSin.w;}
	#endif
	#endif
	#ifdef KABART
	N=normalize(Tn*xy.x+Bn*xy.y+Ng*sqrt(max(.05,1.-dot(xy,xy))));
	#endif
	#ifdef YUZEY
	N=normalize(N+(ex*ml.x+ey*ml.y)*mat3(uKutuT));
	#endif
	vec3 E=vec3(1.);
	#ifdef LM
	E=texture2D(uLM,vUv1).rgb;E*=E*E;
	#endif
	#ifdef KOSE
	E=vE;
	#endif
	E*=uOlcek*uTitre;
	#ifdef PROB
	{float le=lum(E);E=mix(E,uOrtR*le,.8*(1.-smoothstep(uOrt*2.,uOrt*7.,le)));}// kuytudaki renk lekesini odanin ortalama isigina cek
	#if defined(KABART)||defined(YUZEY)
	if(uProbV>0.){float mp=log2(uProbBoy)-1.6;float a=lum(textureLod(uProb,N,mp).rgb),b=lum(textureLod(uProb,Ng,mp).rgb),k=.05*uOrt+1e-4;float y=clamp((a+k)/(b+k),.4,2.2);
		#ifdef KUMAS
		y=mix(1.,y,.6);
		#else
		y=pow(y,1.45);
		#endif
		E*=mix(1.,clamp(y,.42,1.9),uProbV);}
	E*=mix(1.,max(dot(N,Ng),0.),.55);
	#endif
	#endif
	#ifdef DIS
	float gun=smoothstep(uOrt*1.0,uOrt*2.6,lum(E))*(1.-uDurum);
	#if defined(KABART)||defined(YUZEY)
	if(uDurum<.5){float dg=max(dot(Ng,uGunes),0.);E*=mix(1.,clamp((max(dot(N,uGunes),0.)+.20)/(dg+.20),.35,1.8),.95);}else E*=mix(1.,max(dot(N,Ng),0.),.6);
	#endif
	if(uDurum<.5)E*=mix(vec3(.84,.96,1.18)*.88,vec3(1.05,1.,.92),gun);// golge serin, gunes sicak
	E*=mix(1.,golge,gun);
	#endif
	E*=kov;
	#ifdef KUMAS
	float kv=pow(1.-clamp(dot(N,V),0.,1.),3.);
	#if defined(PROB)&&defined(GECIRGEN)
	if(uProbV>0.)E+=min(textureLod(uProb,-Ng,log2(uProbBoy)-2.).rgb*.30,vec3(uOrt*3.))*uProbV;// perdeden suzulen isik
	#endif
	alb+=(alb*.9+.02)*kv*.8;
	#endif
	vec3 c=alb*(1.-uMetal)*E;
	#ifdef PROB
	if(uProbda<.5&&uProbV>0.){
		// uzakta normal haritasi alasmasini puruzluluge cevir
		vec3 dn=fwidth(N);ruh=clamp(sqrt(ruh*ruh+min(dot(dn,dn)*.35,.12)),.045,1.);
		float nv=clamp(dot(N,V),.001,1.);vec2 ab=cevreBRDF(ruh,nv);vec3 F0=mix(vec3(mix(.075,.04,smoothstep(.08,.4,ruh))),alb,uMetal);vec3 R=reflect(-V,N);if(dot(R,Ng)<0.)R-=1.02*dot(R,Ng)*Ng;
		float ort=clamp(lum(E)/(uOrt*.55+1e-5),0.,1.);float oc=mix(.35,1.,ort)*kov;
		c+=yansi(vP,R,ruh)*(F0*ab.x+ab.y)*oc*uProbV;
	}
	else if(uMetal>.5)c+=alb*E*.6;
	#else
	c+=alb*uMetal*E*.6;
	#endif
	#ifdef DIS
	if(uProbda<.5)c=mix(c,vec3(dot(uGokR,vec3(.3,.4,.3)))*vec3(.92,1.,1.12),1.-exp(-max(uz-12.,0.)*.0006));// havai perspektif
	#endif
	#ifdef TONE_MAPPING
	// goz ayari odadan odaya mesafeyle gecer: iki odanin paylastigi kemerde ton kirilmasin
	if(uGozV>.5){vec3 g=(uGozT*vec4(vP,1.)).xyz;float dg2=length(max(max(uGozA-g,g-uGozB),0.));c*=mix(uPozK/max(toneMappingExposure,1e-4),1.,smoothstep(1.2,3.4,dg2));}
	#endif
	gl_FragColor=vec4(c,1.);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;
// renkli pencere cami: disaridan gelen isikla yanar, bombeli yuzey
const CAM=ON+KUTU+`
varying vec3 vP;varying vec3 vN;varying vec2 vUv;uniform vec3 uRenk;uniform float uIcte;uniform vec3 uGok;uniform float uOrt,uPozG;
float h2(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
float g2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
void main(){
	vec3 V=normalize(cameraPosition-vP),N=normalize(vN);if(dot(N,V)<0.)N=-N;vec2 q=vec2(vP.x+vP.z,vP.y);
	float dal=.72+.38*g2(q*34.)+.16*g2(q*vec2(9.,90.));N=normalize(N+.10*vec3(g2(q*21.)-.5,g2(q*23.+7.)-.5,g2(q*19.+3.)-.5));
	vec3 t=pow(uRenk,vec3(1.9))*1.25;vec3 c=t*uGok*dal*mix(.10,2.3/max(uPozG,.05),uIcte);
	#ifdef PROB
	c+=t*uOrt*mix(1.2,0.,uIcte);
	if(uProbda<.5&&uProbV>0.){float f=.04+.96*pow(1.-max(dot(N,V),0.),5.);c+=yansi(vP,reflect(-V,N),.12)*f*uProbV;}
	#endif
	gl_FragColor=vec4(c,.97);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`;
// ince uflemeli cam (kandil, kadeh, surahi): on-carpilmis alfa
const INCE=ON+KUTU+`
varying vec3 vP;varying vec3 vN;varying vec2 vUv;uniform vec3 uRenk;uniform float uSaydam;uniform float uOlcek;uniform float uTitre;uniform float uKandil;uniform float uOrt;uniform float uRough;
#ifdef KOSE
varying vec3 vE;
#endif
#ifdef LM
uniform sampler2D uLM;varying vec2 vUv1;
#endif
void main(){
	vec3 V=normalize(cameraPosition-vP),N=normalize(vN);if(dot(N,V)<0.)N=-N;float nv=max(dot(N,V),0.),kn=pow(1.-nv,2.2);
	vec3 E=vec3(uOrt);
	#ifdef KOSE
	E=vE*uOlcek;
	#endif
	#ifdef LM
	E=texture2D(uLM,vUv1).rgb;E*=E*E*uOlcek;
	#endif
	E*=uTitre;float a=clamp(uSaydam*(.55+1.1*kn)+kn*.25,0.,.92);vec3 c=uRenk*min(E,vec3(uOrt*5.))*a*(1.+uKandil*.6);
	#ifdef PROB
	if(uProbda<.5&&uProbV>0.){float f=.045+.955*pow(1.-nv,5.);c+=(yansi(vP,reflect(-V,N),uRough)*f*1.35+uRenk*yansi(vP,refract(-V,N,.8),.18)*a*.35)*uProbV;}
	#endif
	gl_FragColor=vec4(c,1.);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	gl_FragColor.a=a;
}`;
// kapali mekan suyu: kurna, tekne, cesme
const SU=ON+KUTU+`
varying vec3 vP;varying vec3 vN;varying vec2 vUv;uniform vec3 uRenk;uniform float uOlcek;uniform float uTitre;uniform float uOrt;
#ifdef KOSE
varying vec3 vE;
#endif
#ifdef LM
uniform sampler2D uLM;varying vec2 vUv1;
#endif
void main(){
	vec3 V=normalize(cameraPosition-vP);vec2 p=vP.xz*9.;
	vec2 g=vec2(cos(p.x*1.7+uT*1.3+sin(p.y*1.1+uT*.7))+.6*cos(p.x*3.1-p.y*2.3+uT*2.1),cos(p.y*1.9-uT*1.1+sin(p.x*1.3-uT*.9))+.6*cos(p.y*2.7+p.x*2.1-uT*1.7));
	vec3 N=normalize(vec3(g.x*.022,1.,g.y*.022));vec3 E=vec3(uOrt);
	#ifdef KOSE
	E=vE*uOlcek;
	#endif
	#ifdef LM
	E=texture2D(uLM,vUv1).rgb;E*=E*E*uOlcek;
	#endif
	float nv=max(dot(N,V),0.),f=.02+.98*pow(1.-nv,5.);vec3 c=uRenk*E*uTitre*.55*(1.-f);
	#ifdef PROB
	if(uProbda<.5&&uProbV>0.)c+=yansi(vP,reflect(-V,N),.06)*f*uProbV;
	#else
	c+=uOrt*f*.6;
	#endif
	gl_FragColor=vec4(c,1.);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	gl_FragColor.a=mix(.45,1.,f);
}`;
// esya altindaki yumusak temas golgesi (carpma karisimi)
const TEMAS=ON+`
varying vec2 vUv;
void main(){vec2 q=abs(vUv*2.-1.);float a=(1.-smoothstep(.35,1.,q.x))*(1.-smoothstep(.35,1.,q.y));gl_FragColor=vec4(vec3(1.-.62*a),1.);}`;
export function malzemeKur(tip,isik,def,un,ek={}){
	const d={};if(isik==='lm')d.LM='';if(isik==='kose')d.KOSE='';for(const k in def)if(def[k])d[k]='';
	if(tip==='opak'){if(un.uSin)d.YUZEY='';if(un.uTek&&d.DOKU!==undefined)d.TEKRARSIZ='';if(un.uKum)d.KUMAS='';if(un.uGec)d.GECIRGEN='';if(un.uH&&d.KABART!==undefined)d.ROLYEF='';}
	const p={uniforms:un,defines:d,vertexShader:TEPE,...ek};
	if(tip==='cam')return new T.ShaderMaterial({...p,fragmentShader:CAM,side:T.DoubleSide});
	if(tip==='kandilcam')return new T.ShaderMaterial({...p,fragmentShader:INCE,side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
	if(tip==='golge')return new T.ShaderMaterial({...p,fragmentShader:TEMAS,transparent:true,depthWrite:false,blending:T.MultiplyBlending,premultipliedAlpha:true,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2});
	if(tip==='su')return new T.ShaderMaterial({...p,fragmentShader:SU,transparent:true,depthWrite:false});
	return new T.ShaderMaterial({...p,fragmentShader:PARCA,side:T.DoubleSide});
}
export {T};
