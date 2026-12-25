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
	color=pow(max(color,0.),vec3(1.16));
	float l=dot(color,vec3(.2126,.7152,.0722));color=max(l+(color-l)*1.14,0.);
	color=O*color;
	color=LINEAR_REC2020_TO_LINEAR_SRGB*pow(max(vec3(0.),color),vec3(2.2));
	return clamp(color,0.,1.);
}`);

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
varying vec3 vP;varying vec3 vN;varying vec2 vUv;
#ifdef KOSE
attribute vec4 _isikg;attribute vec4 _isika;varying vec3 vE;
#endif
#ifdef LM
attribute vec2 uv1;varying vec2 vUv1;
#endif
void main(){
	vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;vUv=uv;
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
#ifdef KABART
uniform sampler2D uNR;uniform float uNstr;
#endif
uniform vec3 uRenk;uniform float uRough;uniform float uMetal;uniform float uOlcek;uniform float uTitre;uniform float uOrt;uniform vec3 uGunes;uniform mat4 uGozT;uniform vec3 uGozA;uniform vec3 uGozB;uniform float uGozV;uniform float uPozK;
void main(){
	vec3 alb=uRenk;
	#ifdef DOKU
	alb*=texture2D(uD,vUv).rgb;
	#endif
	vec3 V=normalize(cameraPosition-vP),Ng=normalize(vN);if(dot(Ng,V)<0.)Ng=-Ng;vec3 N=Ng;float ruh=uRough;
	#ifdef KABART
	vec3 q=texture2D(uNR,vUv).xyz;ruh=q.z;vec2 xy=(q.xy*2.-1.)*uNstr*mix(1.,.12,smoothstep(5.,24.,distance(cameraPosition,vP)));
	vec3 q0=dFdx(vP),q1=dFdy(vP);vec2 s0=dFdx(vUv),s1=dFdy(vUv);vec3 q1p=cross(q1,Ng),q0p=cross(Ng,q0);vec3 Tn=q1p*s0.x+q0p*s1.x,Bn=q1p*s0.y+q0p*s1.y;float de=max(dot(Tn,Tn),dot(Bn,Bn));float o=de==0.?0.:inversesqrt(de);
	N=normalize(Tn*xy.x*o+Bn*xy.y*o+Ng*sqrt(max(.05,1.-dot(xy,xy))));
	#endif
	vec3 E=vec3(1.);
	#ifdef LM
	E=texture2D(uLM,vUv1).rgb;E*=E*E;
	#endif
	#ifdef KOSE
	E=vE;
	#endif
	E*=uOlcek*uTitre;
	#ifdef KABART
	#ifdef PROB
	if(uProbV>0.){float a=lum(textureLod(uProb,N,log2(uProbBoy)-1.5).rgb),b=lum(textureLod(uProb,Ng,log2(uProbBoy)-1.5).rgb),k=.06*uOrt+1e-4;E*=mix(1.,clamp((a+k)/(b+k),.55,1.6),uProbV);}
	float nv0=max(dot(N,Ng),0.);E*=mix(1.,nv0,.45);
	#endif
	#ifdef DIS
	float dg=max(dot(Ng,uGunes),0.);E*=mix(1.,clamp((max(dot(N,uGunes),0.)+.22)/(dg+.22),.5,1.6),.85);
	#endif
	#endif
	vec3 c=alb*(1.-uMetal)*E;
	#ifdef PROB
	if(uProbda<.5&&uProbV>0.){
		// uzakta normal haritasi alasmasini puruzluluge cevir
		vec3 dn=fwidth(N);ruh=clamp(sqrt(ruh*ruh+min(dot(dn,dn)*.35,.12)),.045,1.);
		float nv=clamp(dot(N,V),.001,1.);vec2 ab=cevreBRDF(ruh,nv);vec3 F0=mix(vec3(mix(.075,.04,smoothstep(.08,.4,ruh))),alb,uMetal);vec3 R=reflect(-V,N);if(dot(R,Ng)<0.)R-=1.02*dot(R,Ng)*Ng;
		float ort=clamp(lum(E)/(uOrt*.55+1e-5),0.,1.);float oc=mix(.35,1.,ort);
		c+=yansi(vP,R,ruh)*(F0*ab.x+ab.y)*oc*uProbV;
	}
	else if(uMetal>.5)c+=alb*E*.6;
	#else
	c+=alb*uMetal*E*.6;
	#endif
	#ifdef TONE_MAPPING
	// goz ayari odadan odaya mesafeyle gecer: iki odanin paylastigi kemerde ton kirilmasin
	if(uGozV>.5){vec3 g=(uGozT*vec4(vP,1.)).xyz;float dg2=length(max(max(uGozA-g,g-uGozB),0.));c*=mix(uPozK/max(toneMappingExposure,1e-4),1.,smoothstep(1.2,3.4,dg2));}
	#endif
	gl_FragColor=vec4(c,1.);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`;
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
export function malzemeKur(tip,isik,def,un,ek={}){
	const d={};if(isik==='lm')d.LM='';if(isik==='kose')d.KOSE='';for(const k in def)if(def[k])d[k]='';
	const p={uniforms:un,defines:d,vertexShader:TEPE,...ek};
	if(tip==='cam')return new T.ShaderMaterial({...p,fragmentShader:CAM,side:T.DoubleSide});
	if(tip==='kandilcam')return new T.ShaderMaterial({...p,fragmentShader:INCE,side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
	if(tip==='su')return new T.ShaderMaterial({...p,fragmentShader:SU,transparent:true,depthWrite:false});
	return new T.ShaderMaterial({...p,fragmentShader:PARCA,side:T.DoubleSide});
}
export {T};
