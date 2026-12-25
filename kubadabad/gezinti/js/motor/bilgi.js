// Bilgi noktalari: sabit ekran boyunda halka; duvar arkasindaki gizlenir
import {T} from './golge.js';
export function bilgiKur(liste,carp){
	const n=liste.length;if(!n)return null;const g=new T.BufferGeometry(),y=new Float32Array(n*3),a=new Float32Array(n),hed=new Float32Array(n);liste.forEach((b,i)=>y.set(b.p,i*3));g.setAttribute('position',new T.BufferAttribute(y,3));const A=new T.BufferAttribute(a,1);g.setAttribute('gor',A);g.boundingSphere=new T.Sphere(new T.Vector3(),1e5);
	const m=new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,toneMapped:false,uniforms:{uB:{value:30},uT:{value:0}},vertexShader:'attribute float gor;varying float v;uniform float uB;void main(){v=gor;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=uB*(.7+.3*gor)*clamp(3.2/gl_Position.w,.62,1.);if(gor<.01)gl_Position=vec4(2.,2.,2.,1.);}',
		fragmentShader:'precision highp float;varying float v;uniform float uT;void main(){vec2 q=gl_PointCoord*2.-1.;float r=length(q),w=.05;float h=smoothstep(.62+w,.62,r)*smoothstep(.52-w,.52,r)*.8,o=smoothstep(.20+w,.20,r),d=smoothstep(.98,.5,r)*.20;float n=fract(uT*.25),e=smoothstep(.07,0.,abs(r-mix(.62,.95,n)))*(1.-n)*.3;float a=max(max(h,o),e);gl_FragColor=vec4(mix(vec3(.05,.04,.03),vec3(1.,.95,.84),a/max(a+d*(1.-a),.001)),(a+d*(1.-a))*v);}'});
	const p=new T.Points(g,m);p.frustumCulled=false;p.matrixAutoUpdate=false;p.renderOrder=50;p.name='bilgi';const v=new T.Vector3(),d=new T.Vector3();let son=0,sira=0;
	const engelsiz=(kp,i)=>{v.fromArray(y,i*3);d.subVectors(v,kp);const l=d.length();d.divideScalar(l);const h=carp.isin(kp,d,l-.02);return !h||h.distance>l-.45;};
	return{nesne:p,m,
		guncelle(kam,dt,t){m.uniforms.uT.value=t;son+=dt;if(son>.16){son=0;const L=[];hed.fill(0);for(let i=0;i<n;i++){v.fromArray(y,i*3);const u=v.distanceTo(kam.position);if(u<7&&u>.35){v.project(kam);if(v.z<1&&Math.abs(v.x)<1.05&&Math.abs(v.y)<1.05)L.push([u,i]);}}L.sort((p,q)=>p[0]-q[0]);let say=0;for(const [u,i] of L){if(say>=4)break;if(!engelsiz(kam.position,i))continue;say++;hed[i]=T.MathUtils.smoothstep(7-u,0,2);}}
			let deg=false;for(let i=0;i<n;i++){const e=a[i];a[i]+=(hed[i]-a[i])*(1-Math.exp(-dt*8));if(Math.abs(a[i]-e)>1e-4)deg=true;}if(deg)A.needsUpdate=true;},
		sec(kam,nx,ny,w,h){let en=44,s=null;for(let i=0;i<n;i++){if(a[i]<.25)continue;v.fromArray(y,i*3).project(kam);if(v.z>1)continue;const u=Math.hypot((v.x-nx)*w/2,(v.y-ny)*h/2);if(u<en&&engelsiz(kam.position,i)){en=u;s=liste[i];}}return s;}};
}
