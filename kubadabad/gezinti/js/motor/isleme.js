// Yuksek kalite: kenar yumusatmali ara hedef + hafif isima (bloom) + cok hafif kenar kararmasi
import {T} from './golge.js';
export function islemeKur(r){
	const s=new T.Scene(),k=new T.OrthographicCamera(-1,1,1,-1,0,1),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));const me=new T.Mesh(g);me.frustumCulled=false;s.add(me);
	const V='varying vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';const M=(f,u)=>new T.ShaderMaterial({vertexShader:V,fragmentShader:'precision highp float;varying vec2 q;'+f,uniforms:u,depthTest:false,depthWrite:false,toneMapped:false,blending:T.NoBlending});
	const par=M('uniform sampler2D a;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i%2==0?-1.:1.,i<2?-1.:1.);c+=texture2D(a,q+o*p).rgb;}c*=.25;float l=max(c.r,max(c.g,c.b));float k=smoothstep(.74,1.,l);gl_FragColor=vec4(clamp(c*k*k,0.,1.),1.);}',{a:{value:null},p:{value:new T.Vector2()}});
	const bul=M('uniform sampler2D a;uniform vec2 p;void main(){vec3 c=texture2D(a,q).rgb*.227;c+=(texture2D(a,q+p*1.385).rgb+texture2D(a,q-p*1.385).rgb)*.316;c+=(texture2D(a,q+p*3.231).rgb+texture2D(a,q-p*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}',{a:{value:null},p:{value:new T.Vector2()}});
	// Son gecis GORUNTU uzayinda calisir (ana hedefte ton esleme + sRGB zaten uygulanmis): keskinlestirme, isima, S egrisi, bolunmus ton, kose kararmasi, film greni
	const son=M('uniform sampler2D a;uniform sampler2D b;uniform sampler2D d;uniform float uG;uniform vec2 uP;uniform vec2 uZ;float h(vec2 p){vec3 t=fract(vec3(p.xyx)*.1031);t+=dot(t,t.yzx+33.33);return fract((t.x+t.y)*t.z);}void main(){vec3 c=texture2D(a,q).rgb;vec3 k=texture2D(a,q+vec2(uP.x,0.)).rgb+texture2D(a,q-vec2(uP.x,0.)).rgb+texture2D(a,q+vec2(0.,uP.y)).rgb+texture2D(a,q-vec2(0.,uP.y)).rgb;c=clamp(c+clamp((c*4.-k)*.15,-.045,.045),0.,1.);vec3 e=(texture2D(b,q).rgb*.5+texture2D(d,q).rgb*.95)*uG;c=1.-(1.-c)*(1.-clamp(e,0.,1.));c=mix(c,c*c*(3.-2.*c),.14);float l=dot(c,vec3(.2126,.7152,.0722));c*=mix(vec3(.972,1.,1.034),vec3(1.014,1.,.972),smoothstep(.12,.78,l));vec2 z=q-.5;c*=1.-.12*smoothstep(.06,.5,dot(z,z));c+=(h(gl_FragCoord.xy+uZ)*2.-1.)*(1.2/255.)*mix(.42,1.,smoothstep(.04,.4,l))*mix(1.,.6,smoothstep(.7,1.,l));if(!(c.r+c.g+c.b>=0.))c=vec3(0.);gl_FragColor=vec4(clamp(c,0.,1.),1.);}',{a:{value:null},b:{value:null},d:{value:null},uG:{value:.42},uP:{value:new T.Vector2()},uZ:{value:new T.Vector2()}});
	let ana=null,L=[];const bo=new T.Vector2();
	const ciz=(m,h)=>{me.material=m;r.setRenderTarget(h);r.render(s,k);};
	return{
		boy(){r.getDrawingBufferSize(bo);const w=bo.x,h=bo.y;if(ana&&ana.width===w&&ana.height===h)return;this.sil();ana=new T.WebGLRenderTarget(w,h,{samples:4,colorSpace:T.SRGBColorSpace,generateMipmaps:false});ana.isXRRenderTarget=true;ana.texture.internalFormat='RGBA8';for(const q of[4,4,12,12])L.push(new T.WebGLRenderTarget(Math.max(2,w/q|0),Math.max(2,h/q|0),{depthBuffer:false}));},
		sil(){ana?.dispose();ana=null;for(const l of L)l.dispose();L=[];},
		render(sahne,kam){this.boy();r.setRenderTarget(ana);r.clear();r.render(sahne,kam);
			par.uniforms.a.value=ana.texture;par.uniforms.p.value.set(1/ana.width,1/ana.height);ciz(par,L[0]);
			bul.uniforms.a.value=L[0].texture;bul.uniforms.p.value.set(1.2/L[0].width,0);ciz(bul,L[1]);bul.uniforms.a.value=L[1].texture;bul.uniforms.p.value.set(0,1.2/L[0].height);ciz(bul,L[0]);
			bul.uniforms.a.value=L[0].texture;bul.uniforms.p.value.set(1.4/L[2].width,0);ciz(bul,L[3]);bul.uniforms.a.value=L[3].texture;bul.uniforms.p.value.set(0,1.4/L[2].height);ciz(bul,L[2]);
			const zk=Math.floor(performance.now()*.024)%97;son.uniforms.uZ.value.set(zk*37%211,zk*59%193);son.uniforms.uP.value.set(1/ana.width,1/ana.height);son.uniforms.a.value=ana.texture;son.uniforms.b.value=L[0].texture;son.uniforms.d.value=L[2].texture;ciz(son,null);}
	};
}
