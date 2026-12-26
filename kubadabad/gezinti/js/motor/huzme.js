// Pencereden giren gunes huzmesi: her pencere icin 3 paralel saydam levha, tek cizim cagrisi.
// pencereler: [{m:[x,y,z], n:[nx,ny,nz], w, h, zemin?}]  (metre; n iceri bakan birim normal; zemin verilmezse m.y - h/2 - 1.2)
const DILIM = 3, ESIK = 0.15, ENCOK = 14, TAVAN = 0.07; // TAVAN: uc levha ust uste binince en cok eklenen dogrusal parlaklik

const KOSE = `
attribute vec2 aK; attribute vec3 aS; attribute vec4 aP; attribute vec3 aN;
uniform vec3 uGunes; varying vec3 vW; varying vec2 vU; varying vec3 vD; varying float vG, vL;
void main(){
  vec3 y=-normalize(uGunes);
  float k=dot(y,aN);
  // position: pencere uzerindeki nokta; aK.x: -1..1 levha boyu (pencere yuksekligi), aK.y: 0 cam, 1 zemin
  float boy=y.y<-.02?min((position.y-aP.x)/-y.y,aP.y):aP.y; boy=max(boy,0.);
  vec3 p=position+y*boy*aK.y;
  vW=p; vU=aK; vL=boy*aK.y; vD=normalize(cross(aS,y)+vec3(1e-5));
  vG=k>.15?smoothstep(.15,.32,k)*aP.z:0.;
  vec4 g=projectionMatrix*viewMatrix*vec4(p,1.);
  if(vG<=0.) g=vec4(2.,2.,2.,1.); // gunes almayan pencere: kirpma disina
  gl_Position=g;
}`;

const PARCA = `
precision highp float;
uniform float uT, uDurum, uGuc; uniform vec3 uRenk;
varying vec3 vW; varying vec2 vU; varying vec3 vD; varying float vG, vL;
float kar(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float gur(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(kar(i),kar(i+vec3(1.,0.,0.)),f.x),mix(kar(i+vec3(0.,1.,0.)),kar(i+vec3(1.,1.,0.)),f.x),f.y),
             mix(mix(kar(i+vec3(0.,0.,1.)),kar(i+vec3(1.,0.,1.)),f.x),mix(kar(i+vec3(0.,1.,1.)),kar(i+vec3(1.,1.,1.)),f.x),f.y),f.z); }
void main(){
  float gun=1.-clamp(uDurum,0.,1.);
  if(gun<=.002) discard;
  vec3 b=vW-cameraPosition; float u=length(b); b/=max(u,1e-4);
  float a=exp(-vL*.24);                                  // boyunca sonum
  a*=1.-smoothstep(.45,1.,abs(vU.x));                    // yan kenarlar
  a*=smoothstep(0.,.05,vU.y)*(1.-smoothstep(.80,1.,vU.y)); // cam ve zemin ucu
  a*=smoothstep(.3,1.5,u);                               // kameraya yakin
  a*=smoothstep(.06,.45,abs(dot(b,normalize(vD))));      // siyirarak bakis
  vec3 q=vW*1.35+vec3(uT*.035,-uT*.022,uT*.028);
  float t=gur(q)*.62+gur(q*2.7+vec3(7.3,uT*.05,1.9))*.38;
  a*=mix(.45,1.,smoothstep(.25,.75,t));
  gl_FragColor=vec4(uRenk*(uGuc*a*vG*gun),1.);
}`;

export function huzmeKur(THREE, pencereler, ortak) {
  const grup = new THREE.Group(); grup.name = 'huzme';
  const liste = (Array.isArray(pencereler) ? pencereler : []).filter(p => p && p.m && p.n && p.w > 0 && p.h > 0);
  if (!liste.length) return grup;

  const kose = [], aK = [], aS = [], aP = [], aN = [], dizin = [];
  const kutu = new THREE.Box3(), v = new THREE.Vector3();
  for (const p of liste) {
    const n = new THREE.Vector3(...p.n).normalize();
    const yan = new THREE.Vector3(0, 1, 0).cross(n);
    if (yan.lengthSq() < 1e-6) yan.set(1, 0, 0);
    yan.normalize();
    const dik = new THREE.Vector3().crossVectors(n, yan).normalize();
    const zemin = p.zemin ?? p.m[1] - p.h / 2 - 1.2, pay = (p.guc ?? 1) / DILIM;
    for (let d = 0; d < DILIM; d++) {
      // dik levhalar pencere eni boyunca yan yana: yandan bakinca huzme gorunur
      const yer = ((d + .5) / DILIM - .5) * p.w, i0 = kose.length / 3;
      for (const [s, t] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) {
        v.set(...p.m).addScaledVector(dik, s * p.h / 2).addScaledVector(yan, yer);
        kose.push(v.x, v.y, v.z); aK.push(s, t); aS.push(dik.x, dik.y, dik.z);
        aP.push(zemin, ENCOK, pay, d); aN.push(n.x, n.y, n.z);
        kutu.expandByPoint(v);
      }
      dizin.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(kose, 3));
  g.setAttribute('aK', new THREE.Float32BufferAttribute(aK, 2));
  g.setAttribute('aS', new THREE.Float32BufferAttribute(aS, 3));
  g.setAttribute('aP', new THREE.Float32BufferAttribute(aP, 4));
  g.setAttribute('aN', new THREE.Float32BufferAttribute(aN, 3));
  g.setIndex(dizin);
  g.boundingBox = kutu.expandByScalar(ENCOK); // levhalar golgelendiricide uzar
  g.boundingSphere = kutu.getBoundingSphere(new THREE.Sphere());

  const m = new THREE.ShaderMaterial({
    name: 'huzme', vertexShader: KOSE, fragmentShader: PARCA,
    uniforms: { uGunes: ortak.uGunes, uT: ortak.uT, uDurum: ortak.uDurum, uGuc: { value: TAVAN }, uRenk: { value: new THREE.Color().setRGB(1, .90, .74) } },
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true, side: THREE.DoubleSide, toneMapped: false,
  });
  const ag = new THREE.Mesh(g, m);
  ag.name = 'huzme_ag'; ag.renderOrder = 12; ag.castShadow = ag.receiveShadow = false; ag.matrixAutoUpdate = false;
  ag.raycast = () => {};
  // aksam ve gunessiz durumda cizim cagrisi hic yapilmasin
  const gunesli = () => { const y = ortak.uGunes.value; return liste.some(p => -(y.x * p.n[0] + y.y * p.n[1] + y.z * p.n[2]) > ESIK); };
  grup.userData.guncelle = () => { grup.visible = ortak.uDurum.value < .998 && gunesli(); };
  grup.userData.guncelle();
  grup.add(ag);
  return grup;
}
