// Gol: iki olcekli dalga, Fresnel, gokyuzu kubu + istenirse duzlemsel yansima
import {T} from './golge.js';
export function suKur(r,sahne,ortak){
	const u={uT:ortak.uT,uBeyaz:ortak.uBeyaz,uGok:{value:null},uGokV:{value:0},uAyna:{value:null},uAynaV:{value:0},uAynaM:{value:new T.Matrix4()},uGunes:ortak.uGunes,uGunesR:ortak.uGunesR,uDerin:{value:new T.Color(.010,.045,.055)},uGokR:ortak.uGokR};
	const m=new T.ShaderMaterial({uniforms:u,vertexShader:`precision highp float;uniform mat4 uAynaM;varying vec3 vP;varying vec4 vA;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vA=uAynaM*w;gl_Position=projectionMatrix*viewMatrix*w;}`,
	fragmentShader:`precision highp float;uniform float uT;uniform samplerCube uGok;uniform float uGokV;uniform sampler2D uAyna;uniform float uAynaV;uniform vec3 uGunes;uniform vec3 uGunesR;uniform vec3 uDerin;uniform vec3 uGokR;varying vec3 vP;varying vec4 vA;
	vec2 h(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453)*2.-1.;}
	vec3 n2(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.),d=30.*f*f*(f*(f-2.)+1.);vec2 a=h(i),b=h(i+vec2(1,0)),c=h(i+vec2(0,1)),e=h(i+1.);float va=dot(a,f),vb=dot(b,f-vec2(1,0)),vc=dot(c,f-vec2(0,1)),ve=dot(e,f-1.);return vec3(va+u.x*(vb-va)+u.y*(vc-va)+u.x*u.y*(va-vb-vc+ve),a+u.x*(b-a)+u.y*(c-a)+u.x*u.y*(a-b-c+e)+d*(u.yx*(va-vb-vc+ve)+vec2(vb,vc)-va));}
	void main(){vec3 V=cameraPosition-vP;float uz=length(V);V/=uz;vec2 p=vP.xz;float s=1./(1.+uz*.02),s2=1./(1.+uz*.006);
		vec2 g=n2(p*.16+vec2(uT*.10,uT*.06)).yz*.055+n2(p*vec2(.55,.40)+vec2(-uT*.22,uT*.16)).yz*.075*s2+n2(p*1.7+vec2(uT*.45,-uT*.30)).yz*.070*s+n2(p*4.6+vec2(-uT*.7,-uT*.55)).yz*.045*s*s;
		float ru=.75+.5*n2(p*.018+uT*.01).x;g*=ru*(.55+.45*s2);
		vec3 N=normalize(vec3(-g.x,1.,-g.y));float nv=max(dot(N,V),.02),f=.02+.98*pow(1.-nv,5.);f=mix(f,min(f,.72),smoothstep(60.,900.,uz));vec3 R=reflect(-V,N);R.y=abs(R.y)+.015;
		vec3 gk=mix(uGokR*(1.1-.5*R.y),min(textureLod(uGok,R,1.2).rgb,vec3(30.)),uGokV);
		if(uAynaV>0.){vec2 a=vA.xy/vA.w+vec2(-g.x,-g.y)*(.10+.35/(1.+uz*.05));vec4 y=texture2D(uAyna,clamp(a,.002,.998));gk=mix(gk,y.rgb,uAynaV*y.a);}
		vec3 c=uDerin*uGokR*1.6*(1.-f)+gk*f;vec3 H=normalize(V+uGunes);float a2=.0035+.02*(1.-s2);float d=max(dot(N,H),0.);float D=a2/(3.1416*pow(d*d*(a2-1.)+1.,2.));c+=uGunesR*min(D,60.)*f*.35*step(0.,uGunes.y);
		gl_FragColor=vec4(c,1.);
		#include <tonemapping_fragment>
		#include <colorspace_fragment>
	}`});
	const rt={v:null};const vk=new T.PerspectiveCamera(),pl=new T.Plane(),n=new T.Vector3(0,1,0),v4=new T.Vector4(),q4=new T.Vector4(),cp=new T.Vector4();
	return{m,u,yamali:false,
		yamala(mt){// dis cevrenin kendi golune duzlemsel yansima ekler; kalibi tutmazsa false
			const H='vec3 y=gokRenk(normalize(r),0.);';if(!mt?.fragmentShader?.includes(H)||!mt.fragmentShader.includes('vec3 n=normalize(vec3(e.x,1.,e.y));'))return false;
			mt.uniforms.uAyna=u.uAyna;mt.uniforms.uAynaV=u.uAynaV;mt.uniforms.uAynaM=u.uAynaM;
			mt.vertexShader='uniform mat4 uAynaM;varying vec4 vAy;'+mt.vertexShader.replace(/void main\(\)\s*\{/,'void main(){vAy=uAynaM*modelMatrix*vec4(position,1.);');
			mt.fragmentShader='uniform sampler2D uAyna;uniform float uAynaV;varying vec4 vAy;'+mt.fragmentShader.replace(H,H+'if(uAynaV>0.){vec2 ya=vAy.xy/vAy.w+vec2(-e.x,-abs(e.y)*1.6)*(.12+.5/(1.+d*.06));vec4 yy=texture2D(uAyna,clamp(ya,.003,.997));y=mix(y,yy.rgb,uAynaV*clamp(yy.a,0.,1.));}');
			mt.needsUpdate=true;this.yamali=true;return true;},
		boy(b){rt.v?.dispose();rt.v=b?new T.WebGLRenderTarget(b,b,{type:T.HalfFloatType}):null;u.uAyna.value=rt.v?.texture??null;u.uAynaV.value=0;},
		gok(t){u.uGok.value=t;u.uGokV.value=t?1:0;},
		ayna(kam,mesh,once,sonra){// su duzleminin altindan ayna goruntusu
			if(!rt.v){u.uAynaV.value=0;return;}const y=mesh.userData.duzey??0;if(kam.position.y<y+.1)return;
			vk.fov=kam.fov;vk.aspect=kam.aspect;vk.near=kam.near;vk.far=kam.far;vk.projectionMatrix.copy(kam.projectionMatrix);vk.position.set(kam.position.x,2*y-kam.position.y,kam.position.z);
			const e=new T.Euler().copy(kam.rotation);vk.rotation.set(-e.x,e.y,-e.z,'YXZ');vk.updateMatrixWorld(true);vk.projectionMatrixInverse.copy(vk.projectionMatrix).invert();
			u.uAynaM.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vk.projectionMatrix).multiply(vk.matrixWorldInverse);
			// egik yakin duzlem
			pl.setFromNormalAndCoplanarPoint(n,new T.Vector3(0,y-.03,0)).applyMatrix4(vk.matrixWorldInverse);cp.set(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant);const P=vk.projectionMatrix.elements;q4.set((Math.sign(cp.x)+P[8])/P[0],(Math.sign(cp.y)+P[9])/P[5],-1,(1+P[10])/P[14]);cp.multiplyScalar(2/cp.dot(q4));P[2]=cp.x;P[6]=cp.y;P[10]=cp.z+1;P[14]=cp.w;
			const g=mesh.visible;mesh.visible=false;once?.();const r0=r.getRenderTarget(),ca=r.getClearAlpha();r.setClearAlpha(0);r.setRenderTarget(rt.v);r.clear();r.render(sahne,vk);r.setRenderTarget(r0);r.setClearAlpha(ca);sonra?.();mesh.visible=g;u.uAynaV.value=1;}
	};
}
