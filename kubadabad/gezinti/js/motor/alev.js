// Kandil alevleri ve hale: tek cizimde ornekli kartlar
import {T} from './golge.js';
export function alevKur(liste,ortak){
	if(!liste?.length)return null;
	const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);
	const n=liste.length,y=new Float32Array(n*3),f=new Float32Array(n);liste.forEach((p,i)=>{y.set(p,i*3);f[i]=(i*7.13)%6.28;});g.setAttribute('yer',new T.InstancedBufferAttribute(y,3));g.setAttribute('faz',new T.InstancedBufferAttribute(f,1));g.instanceCount=n;g.boundingSphere=new T.Sphere(new T.Vector3(),1e5);
	const ay={transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendDstAlpha:T.OneFactor,blendSrcAlpha:T.ZeroFactor};
	const T0=`precision highp float;attribute vec3 yer;attribute float faz;uniform float uT;varying vec2 q;varying float tt;varying float uz;`;
	const alev=new T.ShaderMaterial({uniforms:{uT:ortak.uT,uGuc:ortak.uAlev,uBeyaz:ortak.uBeyaz},...ay,
		vertexShader:T0+`void main(){q=position.xy;tt=uT+faz*3.;vec3 s=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0]));float b=1.+.10*sin(tt*11.)+.07*sin(tt*17.3);vec3 w=yer+s*q.x*.017+vec3(0.,(q.y*.5+.5)*.062*b-.014,0.);w.x+=.004*sin(tt*5.)*(q.y*.5+.5);uz=distance(w,cameraPosition);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
		fragmentShader:`precision highp float;uniform float uGuc;varying vec2 q;varying float tt;varying float uz;void main(){float y=q.y*.5+.5;float x=q.x+.22*y*sin(tt*7.+y*5.);float g=.62*pow(max(sin(pow(clamp(y,0.,1.),.62)*3.1416),0.),.9)*(1.-.45*y);float d=abs(x)/max(g,.001);float a=smoothstep(1.,.35,d)*smoothstep(0.,.10,y);
		vec3 c=mix(vec3(1.,.42,.09),vec3(1.,.80,.42),smoothstep(.9,.1,d))*a;c=mix(c,vec3(.12,.2,.9)*a*.5,smoothstep(.22,.0,y));gl_FragColor=vec4(c*26.*uGuc,1.);
		#include <tonemapping_fragment>
		#include <colorspace_fragment>
		}`});
	const hale=new T.ShaderMaterial({uniforms:{uT:ortak.uT,uGuc:ortak.uAlev,uBeyaz:ortak.uBeyaz},...ay,
		vertexShader:T0+`void main(){q=position.xy;tt=uT+faz*3.;vec4 m=viewMatrix*vec4(yer+vec3(0.,.02,0.),1.);float r=.17;m.xy+=q*r;m.z+=.10;gl_Position=projectionMatrix*m;}`,
		fragmentShader:`precision highp float;uniform float uGuc;varying vec2 q;varying float tt;void main(){float r=length(q);float a=max(0.,1.-r);a=a*a*a*.55+exp(-r*r*34.)*.6;gl_FragColor=vec4(vec3(1.,.50,.17)*a*.30*uGuc*(1.+.12*sin(tt*13.)),1.);gl_FragColor.rgb=pow(clamp(gl_FragColor.rgb,0.,1.),vec3(.4545))*smoothstep(1.,.7,r);}`,toneMapped:false});
	const G=new T.Group();for(const m of[alev,hale]){const o=new T.Mesh(g,m);o.frustumCulled=false;o.matrixAutoUpdate=false;o.renderOrder=20+(m===hale);G.add(o);}G.name='alevler';return G;
}
