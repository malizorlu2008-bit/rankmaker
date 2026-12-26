// Dış çevre: arazi, bitkiler, gökyüzü, uzak dağlar, göl. Veri: data/dis.bin + tex/dis_*.webp (work/discevre.py üretir)
const KOK = new URL('..', import.meta.url).href;
const AYAR = {
  dusuk: { agac: 20, cimR: 13, cimS: .62, cimN: 1600, kaya: 45, orman: .45, saz: .6 },
  orta: { agac: 34, cimR: 21, cimS: .48, cimN: 6500, kaya: 80, orman: 1, saz: 1 },
  yuksek: { agac: 55, cimR: 30, cimS: .42, cimN: 16500, kaya: 130, orman: 1, saz: 1 },
};
const TUR = ['Servi_0', 'Servi_1', 'Servi_2', 'Kavak_0', 'Kavak_1', 'Agac_0', 'Agac_1', 'Agac_2', 'Cali_0', 'Cali_1', 'Cali_2'];

const ORTAK = /* glsl */`
uniform vec3 uGunes; uniform vec3 uGunesE; uniform vec3 uSh[9];
vec3 ortamE(vec3 n){ vec3 e=uSh[0]*.282095+uSh[1]*.488603*n.y+uSh[2]*.488603*n.z+uSh[3]*.488603*n.x+uSh[4]*1.092548*n.x*n.y+uSh[5]*1.092548*n.y*n.z+uSh[6]*.315392*(3.*n.z*n.z-1.)+uSh[7]*1.092548*n.x*n.z+uSh[8]*.546274*(n.x*n.x-n.y*n.y);
  vec3 u=uSh[0]*.282095+uSh[1]*.488603+uSh[6]*-.315392; vec3 yer=(u+uGunesE*max(uGunes.y,0.))*vec3(.13,.14,.07);
  return max(e,vec3(0.))+yer*(.5-.5*n.y); }
vec3 cz(vec3 c){ return c*c*(c*.305306011+.682171111)+c*.012522878; }
`;
export const GOK_GLSL = /* glsl */`
uniform sampler2D tGok; uniform sampler2D tDag; uniform float uGokS; uniform float uDagS; uniform vec3 uDiskE; uniform vec3 uGunesYon;
vec3 gokRenk(vec3 d, float disk){
  float az=atan(-d.z,d.x)/6.2831853; float el=asin(clamp(d.y,-1.,1.)); float u=fract(.5-az);
  vec3 c=textureLod(tGok,vec2(u,clamp((.5-el/3.14159265)/.52,.002,.994)),0.).rgb; c=c*c*uGokS;
  if(disk>0.){ float s=dot(d,uGunesYon); c+=uDiskE*smoothstep(.99994,.99998,s); }
  float v=(11.-degrees(el))/12.;
  if(v>0.02){ v=min(v,.985); float h=u<.5?0.:.5; vec4 m=textureLod(tDag,vec2(clamp(fract(u*2.),.0002,.9998),h+v*.5),0.); m.a=clamp((m.a-.02)/.96,0.,1.); vec3 pu=textureLod(tGok,vec2(u,.4915),0.).rgb; vec3 dg=m.rgb*m.rgb*uDagS*.80, ps=pu*pu*uGokS; float lg=dot(dg,vec3(.2126,.7152,.0722)), lp=dot(ps,vec3(.2126,.7152,.0722)), ks=smoothstep(.10,.75,lg/max(lp,1e-4));
    float yk=smoothstep(0.,5.5,degrees(el)); vec3 tn=mix(vec3(.82,1.05,.66),vec3(1.16,1.,.74),ks); vec3 dt=mix(dg,lg*tn,.85)*mix(.50,.88,ks);
    c=mix(c,mix(dt,mix(ps,vec3(lp)*vec3(.94,1.,1.07),.5),mix(.34,.16,yk)),m.a); }
  return c; }
float gurultu(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
`;
const SON = /* glsl */`
#include <tonemapping_fragment>
#include <colorspace_fragment>
`;

export async function disKur({ THREE: T, kalite: K0 = 'orta', durum: D0 = 'gunduz', ilerleme = () => {} }) {
  const grup = new T.Group(); grup.name = 'Dis';
  // ---------------- veri
  const tamp = await (await fetch(KOK + 'data/dis.bin')).arrayBuffer(); ilerleme(.35);
  const hn = new DataView(tamp).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(tamp, 4, hn))), t0 = 4 + hn;
  const TT = { i16: Int16Array, u16: Uint16Array, u8: Uint8Array, i8: Int8Array, f32: Float32Array, u32: Uint32Array };
  const dizi = (q) => new TT[q.t](tamp, t0 + q.o, q.n);
  const res = (u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(u)); i.src = KOK + u; });
  const doku = async (u, o = {}) => { const t = new T.Texture(await res(u)); t.flipY = false; t.colorSpace = T.NoColorSpace; t.wrapS = t.wrapT = o.tekrar ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.generateMipmaps = !!o.mip; t.minFilter = o.mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = o.an || 1; t.needsUpdate = true; return t; };
  const bitkiDoku = async () => { // renk + saydamlık ayrı dosya: tarayıcı saydam pikselin rengini silmesin
    const [a, b] = await Promise.all([res('tex/dis_bitki.webp'), res('tex/dis_bitki_a.webp')]), w = a.width, h = a.height, c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); const A = g.getImageData(0, 0, w, h).data; g.drawImage(a, 0, 0); const R = g.getImageData(0, 0, w, h).data;
    for (let i = 0; i < A.length; i += 4) R[i + 3] = A[i];
    const t = new T.DataTexture(new Uint8Array(R.buffer), w, h, T.RGBAFormat); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
  };
  const [tBitki, tRenk, tZemin] = await Promise.all([bitkiDoku(), doku('tex/dis_renk.webp'), doku('tex/dis_zemin.webp', { tekrar: 1, mip: 1, an: 8 })]); ilerleme(.7);
  const bos = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); bos.needsUpdate = true;
  const U = { // tüm malzemelerin paylaştığı değerler
    uGunes: { value: new T.Vector3(0, 1, 0) }, uGunesYon: null, uGunesE: { value: new T.Vector3() }, uSh: { value: Array.from({ length: 9 }, () => new T.Vector3()) },
    uT: { value: 0 }, tBitki: { value: tBitki }, tRenk: { value: tRenk }, tZemin: { value: tZemin }, tGok: { value: bos }, tDag: { value: bos }, tLm: { value: bos }, uLm: { value: 0 }, uGokS: { value: 1 }, uDagS: { value: 1 }, uDiskE: { value: new T.Vector3() },
    uAk: { value: new T.Vector3(...J.ak) }, uAgacR: { value: 36 }, uCimR: { value: 24 }, uGoz: { value: new T.Vector3() },
  }; U.uGunesYon = U.uGunes;
  const mal = (o) => new T.ShaderMaterial({ ...o, uniforms: { ...U, ...(o.uniforms || {}) } });
  const LMG = /* glsl */`uniform sampler2D tLm; uniform float uLm; uniform vec3 uAk; uniform sampler2D tRenk;
  vec2 akUv(vec2 p){ return (p-uAk.xy)/uAk.z; }
  float akIc(vec2 u){ vec2 e=min(u,1.-u); return smoothstep(0.,.03,min(e.x,e.y)); }`;
  const geo = (ad) => {
    const q = J.geo[ad], g = new T.BufferGeometry(), p = dizi(q.p);
    if (q.ps) { const f = new Float32Array(p.length); for (let i = 0; i < f.length; i++) f[i] = p[i] * q.ps; g.setAttribute('position', new T.BufferAttribute(f, 3)); } else g.setAttribute('position', new T.BufferAttribute(p, 3));
    if (q.nr) g.setAttribute('normal', new T.BufferAttribute(dizi(q.nr), 4, true));
    if (q.uv) g.setAttribute('uv', new T.BufferAttribute(dizi(q.uv), 2, true));
    if (q.a) g.setAttribute('ek', new T.BufferAttribute(dizi(q.a), 4, true));
    if (q.c) g.setAttribute('renk', new T.BufferAttribute(dizi(q.c), 4, true));
    if (q.d) g.setAttribute('derin', new T.BufferAttribute(dizi(q.d), 1, true));
    g.setIndex(new T.BufferAttribute(dizi(q.f), 1)); return g;
  };
  // ---------------- gökyüzü + uzak dağ kuşağı (tek üçgen, en arkada)
  const gg = new T.BufferGeometry(); gg.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  const gokM = mal({ depthTest: false, depthWrite: false, vertexShader: `varying vec3 vD; void main(){ vec4 q=inverse(projectionMatrix)*vec4(position.xy,1.,1.); vD=transpose(mat3(viewMatrix))*(q.xyz/q.w); gl_Position=vec4(position.xy,1.,1.); }`,
    fragmentShader: GOK_GLSL + `varying vec3 vD; void main(){ vec3 c=gokRenk(normalize(vD),1.); gl_FragColor=vec4(c*(1.+(gurultu(gl_FragCoord.xy)-.5)*.035),1.); ${SON} }` });
  const gok = new T.Mesh(gg, gokM); gok.name = 'Gok'; gok.frustumCulled = false; gok.renderOrder = -1000; grup.add(gok);
  // ---------------- arazi
  const ARF = /* glsl */`
  uniform sampler2D tZemin; varying vec3 vP; varying vec3 vN; varying vec3 vR;
  void main(){
    vec3 n=normalize(vN); vec2 u=akUv(vP.xz); float ic=akIc(u); vec3 c=cz(vR); float t=smoothstep(.02,.16,vR.r-vR.g+.05);
    vec2 uc=clamp(u,.001,.999); vec3 yk=cz(texture2D(tRenk,vec2(uc.x,uc.y*.5)).rgb); float yt=texture2D(tRenk,vec2(uc.x,.5+uc.y*.5)).r; c=mix(c,yk,ic); t=mix(t,yt,ic);
    vec2 p=vP.xz; float m1=texture2D(tZemin,p/61.).b,m2=texture2D(tZemin,p.yx/17.3+.37).b; float d=distance(vP,cameraPosition);
    vec3 a=texture2D(tZemin,p/2.1).rgb; vec2 q=mat2(.829,.559,-.559,.829)*p; vec3 b=texture2D(tZemin,q/3.37+.21).rgb; vec3 z=mix(a,b,smoothstep(.35,.65,m2));
    vec3 z2=texture2D(tZemin,q/11.7).rgb; float y=smoothstep(4.,26.,d); z=mix(z,z2,y*.65);
    float gt=clamp(t+(m2-.5)*.55*step(.03,t)+(z.g-z.r)*.9*step(.03,t),0.,1.); gt=smoothstep(.32,.68,gt);
    float gr=mix(z.r,z.g,gt)/.42; gr=mix(gr,1.,-.15); 
    c*=mix(vec3(.225,.262,.205),vec3(.30,.262,.215),gt); // Cycles'taki çim dokusunun ortalaması
    { float yk=1.-smoothstep(2.5,13.,d); if(yk>0.){ vec3 e1=texture2D(tZemin,p/.71+.13).rgb, e2=texture2D(tZemin,q/.23).rgb; float in1=mix(e1.r,e1.g,gt)/.42, in2=mix(e2.r,e2.g,gt)/.42; gr*=mix(1.,clamp(mix(in1,in1*in2,.45),.35,1.9),yk*.62); } }
    c*=gr*(.72+.56*m1)*(.80+.40*m2); c=mix(c,c*vec3(1.14,.98,.80),(1.-gt)*smoothstep(.42,.75,m1)*.7);
    vec3 E=ortamE(n)+uGunesE*max(dot(n,uGunes),0.);
    if(uLm>0.){ vec3 l=texture2D(tLm,uc).rgb; E=mix(E,l*l*uLm,ic); }
    float su=smoothstep(.10,-.03,vP.y); c*=mix(1.,.55,su);
    gl_FragColor=vec4(c*E,1.); ${SON} }`;
  const arazi = new T.Mesh(geo('Arazi'), mal({ vertexShader: `attribute vec3 renk; varying vec3 vP,vN,vR; void main(){ vP=position; vN=normal; vR=renk; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: ORTAK + LMG + ARF }));
  arazi.name = 'Arazi'; grup.add(arazi);
  // ---------------- bitki ortak kırpma + ışık
  const KIRP = /* glsl */`uniform sampler2D tBitki;
  vec4 yaprak(vec2 uv){ vec4 c=texture2D(tBitki,uv); vec2 s=uv*vec2(2048.,1024.); float mip=max(0.,.5*log2(max(dot(dFdx(s),dFdx(s)),dot(dFdy(s),dFdy(s))))); c.a*=1.+mip*.22; if(c.a<.42) discard; return vec4(cz(c.rgb),c.a); }
  float titre(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
  vec3 bitkiE(vec3 n,float ao,float golge){ float k=dot(n,uGunes); vec3 g=uGunesE*golge*(max(0.,(k+.30)/1.30)*mix(.55,1.,ao)+max(0.,-k*.8+.2)*.22*vec3(1.05,1.15,.55)); return ortamE(n)*ao+g; }`;
  const RUZ = /* glsl */`uniform float uT; vec3 ruzgar(vec3 p,float w,vec3 o){ float f=o.x*.31+o.z*.27; float e=sin(uT*.55+f*.2)*.5+.6; return vec3(sin(uT*1.15+f)+.45*sin(uT*2.9+f*2.3+p.y),0.,cos(uT*.93+f*1.3)+.4*sin(uT*3.3+p.x*1.7))*w*e; }`;
  // ---------------- yakın ağaçlar (ağ)
  const agM = mal({ side: T.DoubleSide, vertexShader: ORTAK + RUZ + /* glsl */`
    attribute vec4 ek; attribute vec4 iP; attribute vec3 iR; varying vec2 vU; varying vec3 vN,vW; varying float vA,vF,vK,vT; uniform float uAgacR;
    void main(){ float c=cos(iR.x),s=sin(iR.x); mat3 M=mat3(c,0.,-s,0.,1.,0.,s,0.,c); vec3 p=M*position*iP.w+iP.xyz; float w=ek.y; p+=ruzgar(position,w*w*.055*iP.w+step(.001,w)*.010,iP.xyz);
      vU=uv; vN=M*normal; vA=ek.x; vK=step(.001,w); vT=iR.y; float d=distance(cameraPosition.xz,iP.xz); vW=p-cameraPosition; vF=1.-smoothstep(uAgacR*.86,uAgacR,d); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: ORTAK + KIRP + /* glsl */`varying vec2 vU; varying vec3 vN,vW; varying float vA,vF,vK,vT; void main(){ float ti=titre(gl_FragCoord.xy); if(ti>vF) discard; vec4 c=yaprak(vU); if(vK>.5){ vec3 fn=normalize(cross(dFdx(vW),dFdy(vW))); if(c.a*smoothstep(.10,.34,abs(dot(fn,normalize(vW))))<.40) discard; } vec3 n=normalize(vN); c.rgb*=mix(vec3(1.),vec3(1.10,1.02,.80),vT*vK)*mix(1.,.86,vK); gl_FragColor=vec4(c.rgb*bitkiE(n,vA,1.),1.); ${SON} }` });
  const yer = dizi(J.yer.agac), nA = yer.length / 6, agaclar = []; // x,y,z,rot,olcek,tur
  const karma = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const inst = (g, n) => { const q = new T.InstancedBufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(g.index); q.instanceCount = n; return q; };
  const dyn = (n, k, tip = Float32Array, norm = false) => { const a = new T.InstancedBufferAttribute(new tip(n * k), k, norm); a.setUsage(T.DynamicDrawUsage); return a; };
  const turler = TUR.map((ad, t) => { const l = []; for (let i = 0; i < nA; i++) if (yer[i * 6 + 5] === t) l.push(i); const g = inst(geo(ad), 0), P = dyn(Math.max(1, l.length), 4), R = dyn(Math.max(1, l.length), 3); g.setAttribute('iP', P); g.setAttribute('iR', R); const m = new T.Mesh(g, agM); m.name = 'Agac_' + ad; m.frustumCulled = false; m.visible = false; grup.add(m); return { l, g, P, R, m }; });
  // ---------------- uzak ağaçlar (kameraya dönen resim)
  const kart = new T.BufferGeometry(); kart.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); kart.setIndex([0, 1, 2, 0, 2, 3]);
  const kaM = (uzak) => mal({ side: T.DoubleSide, vertexShader: ORTAK + `
    attribute vec4 iP; attribute vec4 iU; attribute vec4 iB; varying vec2 vU; varying vec3 vN; varying float vF,vT,vD; uniform float uAgacR;
    void main(){ vec3 o=iP.xyz; vec3 v=cameraPosition-o; v.y=0.; float d=length(v); v/=max(d,.01); vec3 r=vec3(v.z,0.,-v.x); vec3 p=o+r*position.x*iB.x*iP.w; p.y+=(position.y*iB.y-.25)*iP.w;
      vU=iU.xy+vec2(iB.w>0.?position.x+.5:.5-position.x,1.-position.y)*iU.zw; vN=r*position.x*1.7+vec3(0.,(position.y-.35)*1.1,0.)+v*.55; vT=iB.z; vF=${uzak ? '1.' : 'smoothstep(uAgacR*.80,uAgacR*.94,d)'}; vD=d; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: ORTAK + KIRP + `varying vec2 vU; varying vec3 vN; varying float vF,vT,vD; void main(){ if(titre(gl_FragCoord.xy+17.)>vF) discard; vec4 c=yaprak(vU); vec3 n=normalize(vN); c.rgb*=mix(vec3(1.),vec3(1.12,1.02,.78),vT); vec3 E=bitkiE(n,.92,1.); vec3 s=c.rgb*E; ${uzak ? 's=mix(s,(ortamE(vec3(0.,.4,.9))*.30+uGunesE*.03),1.-exp(-vD*.00016));' : ''} gl_FragColor=vec4(s,1.); ${SON} }` });
  const at = J.atlas, boy = J.boy;
  const kartG = (n) => { const g = inst(kart, 0), P = dyn(n, 4), Uu = dyn(n, 4), B = dyn(n, 4); g.setAttribute('iP', P); g.setAttribute('iU', Uu); g.setAttribute('iB', B); return { g, P, U: Uu, B }; };
  const kY = kartG(nA), kartlar = new T.Mesh(kY.g, kaM(false)); kartlar.name = 'AgacKart'; kartlar.frustumCulled = false; grup.add(kartlar);
  { // orman: dört dilim, elenebilir
    const q = J.yer.orman, p = dizi(q.p), b = dizi(q.b), n = q.n, M = kaM(true), H = [7.5, 8, 9.3, 11.5], D = 8;
    for (let d = 0; d < D; d++) {
      const a = Math.floor(n * d / D), e = Math.floor(n * (d + 1) / D), k = kartG(e - a), kut = new T.Box3(), v = new T.Vector3(), sira = Array.from({ length: e - a }, (_, i) => i).sort((x, y) => karma(x) - karma(y));
      sira.forEach((s, i) => { const j = a + s, t = b[j * 3], ad = t < 3 ? TUR[5 + t] : TUR[j % 3], ol = b[j * 3 + 2] / 255 * q.s, B = boy[ad], u = at[ad + '_' + (j & 1)]; v.set(p[j * 3] * q.m, p[j * 3 + 1] * q.m, p[j * 3 + 2] * q.m); kut.expandByPoint(v); const o = ol * H[t] / B[1]; k.P.array.set([v.x, v.y, v.z, o], i * 4); k.U.array.set(u, i * 4); k.B.array.set([B[0], B[1], karma(j), (j >> 1) & 1 ? 1 : -1], i * 4); });
      kut.max.y += 14; k.g.boundingSphere = kut.getBoundingSphere(new T.Sphere()); k.g.instanceCount = e - a; const m = new T.Mesh(k.g, M); m.name = 'Orman' + d; m.userData.n = e - a; grup.add(m); (grup.userData.orman ||= []).push(m);
    }
  }
  // ---------------- çim öbekleri ve sazlık (çapraz kartlar)
  const capraz = (n) => { const P = [], I = [], N = []; for (let i = 0; i < n; i++) { const a = i * Math.PI / n, c = Math.cos(a) * .5, s = Math.sin(a) * .5, o = P.length / 3; P.push(-c, 0, -s, c, 0, s, c, 1, s, -c, 1, -s); N.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(o, o + 1, o + 2, o, o + 2, o + 3); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(N), 2)); g.setIndex(I); return g; };
  const otV = (saz) => ORTAK + LMG + RUZ + /* glsl */`
    attribute vec4 iP; attribute vec4 iU; attribute vec4 iB; uniform vec3 uGoz; uniform float uCimR; varying vec2 vU; varying vec3 vC,vE; varying float vY;
    void main(){ float c=cos(iB.z),s=sin(iB.z); vec3 q=position*vec3(iB.x,iB.y,iB.x)*iP.w; q=vec3(c*q.x+s*q.z,q.y,-s*q.x+c*q.z); vec2 a=clamp(akUv(iP.xz),.001,.999); vec3 g=cz(texture2D(tRenk,vec2(a.x,a.y*.5)).rgb);
      ${saz ? 'float k=smoothstep(1.3,2.8,distance(uGoz.xz,iP.xz)); vC=mix(vec3(1.),vec3(1.2,1.0,.75),iB.w);' : 'float t=texture2D(tRenk,vec2(a.x,.5+a.y*.5)).r; float d=distance(uGoz.xz,iP.xz); float k=(1.-smoothstep(uCimR*.6,uCimR,d))*(1.-smoothstep(.30,.50,t)); float kr=step(1.9,iB.w); vC=g*vec3(.225,.262,.205)*mix(vec3(1.),vec3(1.42,1.16,.86),kr)*(.85+.3*fract(iB.w));'}
      q*=k; vec3 p=iP.xyz+q; p+=ruzgar(q,position.y*position.y*${saz ? '.10' : '.030'}*k,iP.xyz); vU=iU.xy+vec2(uv.x,1.-uv.y)*iU.zw; vY=position.y;
      vec3 n=vec3(0.,1.,0.); vE=ortamE(n)+uGunesE*max(uGunes.y,0.); if(uLm>0.){ vec3 l=texture2D(tLm,a).rgb; vE=l*l*uLm; } gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
  const otF = (saz) => ORTAK + KIRP + /* glsl */`varying vec2 vU; varying vec3 vC,vE; varying float vY; void main(){ vec4 c=yaprak(vU); ${saz ? 'c.rgb*=vC*mix(.40,1.05,smoothstep(0.,.8,vY));' : 'float l=dot(c.rgb,vec3(.3,.6,.1)); float ck=smoothstep(.30,.5,min(c.r,min(c.g,c.b))); c.rgb=mix(vC*mix(1.,clamp(l/.17,.55,1.5),.75)*mix(.92,1.55,vY),vec3(.62,.60,.54),ck);'} gl_FragColor=vec4(c.rgb*vE,1.); ${SON} }`;
  const otKur = (n, saz) => { const g = inst(capraz(saz ? 2 : 3), 0), P = dyn(n, 4), Uu = dyn(n, 4), B = dyn(n, 4); g.setAttribute('iP', P); g.setAttribute('iU', Uu); g.setAttribute('iB', B); const m = new T.Mesh(g, mal({ side: T.DoubleSide, vertexShader: otV(saz), fragmentShader: otF(saz) })); m.frustumCulled = false; grup.add(m); return { g, P, U: Uu, B, m }; };
  const ZM = J.yer.zemin, zz = dizi(ZM.z), zm = dizi(ZM.m), ZN = ZM.n, CMAX = AYAR.yuksek.cimN, cim = otKur(CMAX, false); cim.m.name = 'Cim';
  const zornek = (a, X, Z) => { // AK düzleminde ikidoğrusal örnek (satır 0 = Blender -y ucu)
    const u = Math.min(ZN - 1.001, Math.max(0, (X - J.ak[0]) / J.ak[2] * ZN - .5)), v = Math.min(ZN - 1.001, Math.max(0, (J.ak[1] + J.ak[2] - Z) / J.ak[2] * ZN - .5)), i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * ZN + i; return (a[k] * (1 - f) + a[k + 1] * f) * (1 - g) + (a[k + ZN] * (1 - f) + a[k + ZN + 1] * f) * g; };
  const OT = ['Ot_0', 'Ot_1', 'Ot_2', 'Ot_3'].map((k) => ({ u: at[k], b: boy[k] }));
  { const q = J.yer.saz, p = dizi(q.p), b = dizi(q.b), s = otKur(q.n, true); s.m.name = 'Saz'; for (let i = 0; i < q.n; i++) { const k = 'Saz_' + b[i * 3]; s.P.array.set([p[i * 3] * q.m, p[i * 3 + 1] * q.m, p[i * 3 + 2] * q.m, b[i * 3 + 2] / 255 * q.s], i * 4); s.U.array.set(at[k], i * 4); s.B.array.set([...boy[k], b[i * 3 + 1] / 255 * 6.283, karma(i)], i * 4); } s.g.instanceCount = q.n; grup.userData.saz = s; s.n = q.n; }
  // ---------------- taş döşemede derz ve duvar dibi otları, terasta kır otu (work/disot.py; ışık değeri zeminin ışık haritasından)
  const derzOt = [], uDurum = { value: D0 === 'aksam' ? 1 : 0 };
  try {
    const y = await fetch(KOK + 'data/dis_ot.bin'); if (!y.ok) throw new Error(y.status); const tb = await y.arrayBuffer(), say = JSON.parse(new TextDecoder().decode(new Uint8Array(tb, 0, 64))), V = new Float32Array(tb, 64); let bas = 0;
    const M = mal({ side: T.DoubleSide, uniforms: { uDurum }, vertexShader: ORTAK + RUZ + /* glsl */`
      attribute vec4 iP; attribute vec4 iU; attribute vec4 iB; attribute vec3 iG; attribute vec3 iA; uniform vec3 uGoz; uniform float uDurum; varying vec2 vU; varying vec3 vC,vE,vW; varying float vY;
      void main(){ float c=cos(iB.z),s=sin(iB.z); float kr=step(.70,iB.w); vec3 q=position*vec3(iB.x,iB.y*mix(1.,.58,kr),iB.x)*iP.w; q=vec3(c*q.x+s*q.z,q.y,-s*q.x+c*q.z); float k=1.-smoothstep(22.,38.,distance(uGoz.xz,iP.xz)); q*=k; vec3 p=iP.xyz+q; p+=ruzgar(q*3.,position.y*position.y*.022*k,iP.xyz);
        float t=fract(iB.w*7.3); vC=mix(vec3(.098,.112,.040),vec3(.215,.165,.082),kr)*(.75+.5*t); vE=mix(iG,iA,uDurum); vU=iU.xy+vec2(uv.x,1.-uv.y)*iU.zw; vY=position.y; vW=p-cameraPosition; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: ORTAK + KIRP + /* glsl */`varying vec2 vU; varying vec3 vC,vE,vW; varying float vY; void main(){ vec4 c=yaprak(vU); if(c.a<.42+.50*smoothstep(.40,1.,vY)) discard; float l=dot(c.rgb,vec3(.3,.6,.1)); vec3 b=vC*clamp(l/.17,.5,1.45)*mix(.24,1.12,smoothstep(0.,.60,vY));
        float ar=pow(max(dot(normalize(vW),uGunes),0.),3.); gl_FragColor=vec4(b*vE*(1.+vec3(.9,1.,.4)*ar*1.1*vY),1.); ${SON} }` });
    for (const n of say) {
      const g = inst(capraz(2), n), P = dyn(n, 4), Uu = dyn(n, 4), B = dyn(n, 4), G = dyn(n, 3), A2 = dyn(n, 3), kut = new T.Box3(), v = new T.Vector3();
      for (let i = 0; i < n; i++) { const o = (bas + i) * 10, h = karma(bas + i), h2 = karma(bas + i + 9173), t = OT[h < .5 ? 0 : h < .78 ? 3 : 2]; P.array.set(V.subarray(o, o + 4), i * 4); Uu.array.set(t.u, i * 4); B.array.set([t.b[0] * (.75 + .4 * h2), t.b[1] * (.7 + .8 * h2), h * 39.6, h2], i * 4); G.array.set(V.subarray(o + 4, o + 7), i * 3); A2.array.set(V.subarray(o + 7, o + 10), i * 3); kut.expandByPoint(v.set(V[o], V[o + 1], V[o + 2])); }
      for (const [k, a] of Object.entries({ iP: P, iU: Uu, iB: B, iG: G, iA: A2 })) { a.setUsage(T.StaticDrawUsage); g.setAttribute(k, a); }
      bas += n; g.boundingSphere = kut.getBoundingSphere(new T.Sphere()); const m = new T.Mesh(g, M); m.name = 'DerzOt'; grup.add(m); derzOt.push({ m, n });
    }
  } catch (e) { console.warn('derz otu yok:', e.message); }
  // ---------------- kıyı taşları
  const kaM2 = mal({ vertexShader: ORTAK + LMG + /* glsl */`attribute vec4 iP; attribute vec3 iR; varying vec3 vP,vN; varying float vG; void main(){ float c=cos(iR.x),s=sin(iR.x); mat3 M=mat3(c,0.,-s,0.,1.,0.,s,0.,c); vec3 p=M*position*iP.w+iP.xyz; vP=p; vN=M*normal; vG=iR.y; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: ORTAK + LMG + /* glsl */`uniform sampler2D tZemin; varying vec3 vP,vN; varying float vG; void main(){ vec3 n=normalize(vN); vec3 w=abs(n); w/=w.x+w.y+w.z; float d=texture2D(tZemin,vP.zy/1.9).g*w.x+texture2D(tZemin,vP.xz/1.9).g*w.y+texture2D(tZemin,vP.xy/1.9).g*w.z; float b=texture2D(tZemin,vP.xz/5.+vP.y*.2).b;
      vec3 c=mix(vec3(.115,.106,.090),vec3(.175,.163,.140),vG)*(d/.42)*(.7+.6*b); c*=mix(.5,1.,smoothstep(-.02,.16,vP.y)); vec3 E=ortamE(n)*(.55+.45*smoothstep(-.4,.6,n.y)); vec3 g=uGunesE; if(uLm>0.){ vec3 l=texture2D(tLm,clamp(akUv(vP.xz),.001,.999)).rgb; l=l*l*uLm; g*=clamp((l.g-ortamE(vec3(0.,1.,0.)).g*.7)/max(uGunesE.g*uGunes.y,.01),0.,1.); } gl_FragColor=vec4(c*(E+g*max(dot(n,uGunes),0.)),1.); ${SON} }` });
  const kayalar = [0, 1, 2].map((k) => { const l = []; for (let i = 0; i < nA; i++) if (yer[i * 6 + 5] === 11 + k) l.push(i); const g = inst(geo('Kaya_' + k), 0), P = dyn(l.length, 4), R = dyn(l.length, 3); g.setAttribute('iP', P); g.setAttribute('iR', R); const m = new T.Mesh(g, kaM2); m.name = 'Kaya' + k; m.frustumCulled = false; grup.add(m); return { l, g, P, R, m }; });
  // ---------------- göl (MOTOR kendi su malzemesini takabilir; 'derin' niteliği 0..1 = 0..8 m)
  const dalga = (() => { const n = 256, a = new Float32Array(n * n * 2), d = new Uint8Array(n * n * 4); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; const W = Array.from({ length: 30 }, () => { const f = 2 + r() * 15, y = r() * 6.283; return [Math.round(f * Math.cos(y)), Math.round(f * Math.sin(y)), r() * 6.283, 1 / (1 + f * .5)]; }); const S = new Float32Array(n), C = new Float32Array(n);
    for (const [fx, fy, o, A] of W) { for (let i = 0; i < n; i++) { S[i] = Math.sin(i / n * 6.28318 * fx + o); C[i] = Math.cos(i / n * 6.28318 * fx + o); } for (let y = 0; y < n; y++) { const sy = Math.sin(y / n * 6.28318 * fy), cy = Math.cos(y / n * 6.28318 * fy); for (let x = 0; x < n; x++) { const c = (C[x] * cy - S[x] * sy) * A, i = (y * n + x) * 2; a[i] += c * fx; a[i + 1] += c * fy; } } }
    for (let i = 0; i < n * n; i++) { d[i * 4] = Math.max(0, Math.min(255, 128 + a[i * 2] * 14)); d[i * 4 + 1] = Math.max(0, Math.min(255, 128 + a[i * 2 + 1] * 14)); d[i * 4 + 2] = 255; d[i * 4 + 3] = 255; } const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t; })();
  const gol = new T.Mesh(geo('Gol'), mal({ transparent: true, depthWrite: false, uniforms: { tDalga: { value: dalga } }, vertexShader: `attribute float derin; varying vec3 vP; varying float vD; void main(){ vP=position; vD=derin*8.; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    fragmentShader: ORTAK + GOK_GLSL + /* glsl */`uniform sampler2D tDalga; uniform float uT; varying vec3 vP; varying float vD;
    void main(){ vec3 v=cameraPosition-vP; float d=length(v); v/=d; vec2 p=vP.xz; vec2 a=texture2D(tDalga,p/23.+uT*vec2(.010,.007)).rg+texture2D(tDalga,p.yx/9.1-uT*vec2(.017,.011)).rg-1.; vec2 b=texture2D(tDalga,p/3.3+uT*vec2(.05,-.03)).rg-.5; vec2 e=a*.10+b*.07; e*=1./(1.+d*.004); vec3 n=normalize(vec3(e.x,1.,e.y));
      float k=max(dot(n,v),0.); float F=.02+.98*pow(1.-k,5.); F=min(F,.82); vec3 r=reflect(-v,n); r.y=abs(r.y)+.002; vec3 y=gokRenk(normalize(r),0.); vec3 h=normalize(v+uGunes); y+=uGunesE*pow(max(dot(n,h),0.),420.)*18.*step(.05,uGunes.y);
      float q=1.-exp(-vD*1.15); vec3 c=mix(vec3(.060,.150,.135),vec3(.006,.030,.038),smoothstep(.0,.95,q)); vec3 E=ortamE(vec3(0.,1.,0.))+uGunesE*max(uGunes.y,0.)*.8; float al=mix(.10,.97,q); al=al+(1.-al)*F; vec3 s=(c*E*(1.-F)*mix(.35,1.,q)+y*F)/max(al,.05); float kiyi=smoothstep(0.,.05,vD); gl_FragColor=vec4(s,al*mix(.35,1.,kiyi)); ${SON} }` }));
  gol.name = 'Gol'; gol.renderOrder = 5; grup.add(gol);

  // ---------------- çalışma
  let A = AYAR[K0] || AYAR.orta, kalan = true, sx = 1e9, sz = 1e9, su = false; const onbellek = {};
  function dagit(x, z) {
    let kn = 0; const R = A.agac;
    turler.forEach((t, ti) => { let n = 0; const B = boy[TUR[ti]]; for (const i of t.l) { const o = i * 6, X = yer[o], Y = yer[o + 1], Z = yer[o + 2], s = yer[o + 4], d = Math.hypot(X - x, Z - z), h = karma(i); if (d < R + 3) { t.P.array.set([X, Y, Z, s], n * 4); t.R.array.set([yer[o + 3], h, 0], n * 3); n++; } if (d > R * .8 - 3) { kY.P.array.set([X, Y, Z, s], kn * 4); kY.U.array.set(at[TUR[ti] + '_' + (i & 1)], kn * 4); kY.B.array.set([B[0], B[1], h, i & 2 ? 1 : -1], kn * 4); kn++; } } t.g.instanceCount = n; t.m.visible = n > 0; if (n) { t.P.needsUpdate = t.R.needsUpdate = true; } });
    kY.g.instanceCount = kn; kY.P.needsUpdate = kY.U.needsUpdate = kY.B.needsUpdate = true;
    kayalar.forEach((t) => { let n = 0; for (const i of t.l) { const o = i * 6; if (Math.hypot(yer[o] - x, yer[o + 2] - z) < A.kaya) { t.P.array.set([yer[o], yer[o + 1], yer[o + 2], yer[o + 4]], n * 4); t.R.array.set([yer[o + 3], karma(i), 0], n * 3); n++; } } t.g.instanceCount = n; t.m.visible = n > 0; t.P.needsUpdate = t.R.needsUpdate = true; });
    let n = 0; const r = A.cimR + 2, r2 = r * r, S = A.cimS, NM = Math.min(CMAX, A.cimN);
    dis: for (let gx = Math.floor((x - r) / S); gx * S < x + r; gx++) for (let gz = Math.floor((z - r) / S); gz * S < z + r; gz++) {
      const h = karma(gx * 1.37 + gz * 57.31), h2 = karma(gx * 9.13 - gz * 3.71 + 5), h3 = karma(gx * 4.7 + gz * 13.9 + 11), X = (gx + h * 1.2) * S, Z = (gz + h2 * 1.2) * S; if ((X - x) ** 2 + (Z - z) ** 2 > r2) continue;
      const ob = .5 + .5 * Math.sin(X * .43 + 1.3 * Math.sin(Z * .31)) * Math.cos(Z * .37 + Math.sin(X * .23)), ke = Math.min(X - J.ak[0], J.ak[0] + J.ak[2] - X, Z - J.ak[1], J.ak[1] + J.ak[2] - Z); if (ke < 1) continue; const m = zornek(zm, X, Z) / 255 * Math.min(1, (ke - 1) / 6); if (m < .15 || h3 > m * (.45 + .75 * ob)) continue;
      const kk = h3 * 7.13 % 1, o = OT[kk < .56 ? 0 : kk < .80 ? 3 : 2], kr = (h2 * 31.7) % 1 < .07 + .10 * (1 - ob), s = (.55 + .5 * h2) * (.72 + .5 * ob) * (.6 + .4 * m);
      cim.P.array.set([X, zornek(zz, X, Z) * .01 - .025, Z, s], n * 4); cim.U.array.set(o.u, n * 4); cim.B.array.set([o.b[0], o.b[1], h * 6.283, (h + h3) % 1 + (kr ? 2 : 0)], n * 4); if (++n >= NM) break dis; }
    cim.g.instanceCount = n; cim.m.visible = n > 0; cim.P.needsUpdate = cim.U.needsUpdate = cim.B.needsUpdate = true;
  }
  async function isik(d) {
    const g = J.gok[d]; onbellek[d] ||= Promise.all([doku(`tex/dis_gok_${d}.webp`), doku(`tex/dis_dag_${d}.webp`), J.lm && J.lm[d] ? doku(`tex/dis_lm_${d}.webp`) : null]);
    const [a, b, l] = await onbellek[d]; a.wrapS = T.RepeatWrapping; U.tGok.value = a; U.tDag.value = b; U.tLm.value = l || bos; U.uLm.value = l ? J.lm[d] : 0; U.uGokS.value = g.olcek; U.uDagS.value = g.dagOlcek;
    U.uGunes.value.fromArray(g.gunes); U.uGunesE.value.fromArray(g.gunesE); g.sh.forEach((v, i) => U.uSh.value[i].fromArray(v)); U.uDiskE.value.fromArray(g.gunesE).multiplyScalar(d === 'gunduz' ? 60 : 0); uDurum.value = d === 'aksam' ? 1 : 0; grup.userData.durum = d;
  }
  function kalite(k) { A = AYAR[k] || AYAR.orta; U.uAgacR.value = A.agac; U.uCimR.value = A.cimR; for (const m of grup.userData.orman) m.geometry.instanceCount = Math.floor(m.userData.n * A.orman); const s = grup.userData.saz; s.g.instanceCount = Math.floor(s.n * A.saz); for (const o of derzOt) o.m.geometry.instanceCount = Math.floor(o.n * (k === 'dusuk' ? .4 : k === 'yuksek' ? 1 : .75)); kalan = true; }
  function guncelle(kamera, t) { const e = kamera.matrixWorld.elements, x = e[12], z = e[14]; U.uT.value = t % 3600; U.uGoz.value.set(x, e[13], z); if (kalan || Math.hypot(x - sx, z - sz) > 2) { kalan = false; sx = x; sz = z; dagit(x, z); } }
  kalite(K0); await isik(D0); ilerleme(1);
  return { grup, gol, arazi, isik, guncelle, kalite, sabit: J.gok, ortak: U, gokGLSL: GOK_GLSL, ortamGLSL: ORTAK };
}
