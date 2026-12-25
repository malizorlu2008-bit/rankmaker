// Kapsul-ucgen carpisma, basamak, zemin
import {T} from './golge.js';
import {MeshBVH,CENTER} from '../../vendor/three-mesh-bvh.js';
const R=.25,BOY=1.70,ADIM=.46;
export function carpismaKur(tampon,b){
	const po=new Float32Array(tampon,0,b.kose*3),ix=new Uint32Array(tampon,b.kose*12,b.ucgen*3);
	const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(po,3));g.setIndex(new T.BufferAttribute(new Uint32Array(ix),1));
	const bvh=new MeshBVH(g,{strategy:CENTER,maxLeafTris:10});
	const ray=new T.Ray(),seg=new T.Line3(),kutu=new T.Box3(),tp=new T.Vector3(),cp=new T.Vector3(),asagi=new T.Vector3(0,-1,0);
	const isin=(o,d,uz=200)=>{ray.origin.copy(o);ray.direction.copy(d);return bvh.raycastFirst(ray,T.DoubleSide,0,uz);};
	const zv=new T.Vector3();
	function zemin(x,y,z,ust=ADIM,alt=.9){zv.set(x,y+ust+.02,z);const h=isin(zv,asagi,ust+alt);return h?h.point.y:null;}
	function it(p){// govde kapsulu (basamak yuksekliginin ustunden) disari itilir
		let dokundu=false;
		for(let k=0;k<4;k++){
			seg.start.set(p.x,p.y+ADIM+R,p.z);seg.end.set(p.x,p.y+BOY-R,p.z);kutu.makeEmpty();kutu.expandByPoint(seg.start);kutu.expandByPoint(seg.end);kutu.min.addScalar(-R);kutu.max.addScalar(R);let en=0,nx=0,nz=0;
			bvh.shapecast({intersectsBounds:q=>q.intersectsBox(kutu),intersectsTriangle:t=>{const d=t.closestPointToSegment(seg,tp,cp);if(d<R-1e-4){let dx=cp.x-tp.x,dz=cp.z-tp.z,l=Math.hypot(dx,dz);const ic=R-d;if(l<1e-4)return false;if(ic>en){en=ic;nx=dx/l;nz=dz/l;}}return false;}});
			if(en<=0)break;p.x+=nx*(en+1e-4);p.z+=nz*(en+1e-4);dokundu=true;
		}
		return dokundu;
	}
	function bos(p){seg.start.set(p.x,p.y+ADIM+R,p.z);seg.end.set(p.x,p.y+BOY-R,p.z);kutu.makeEmpty();kutu.expandByPoint(seg.start);kutu.expandByPoint(seg.end);kutu.min.addScalar(-R);kutu.max.addScalar(R);let b=true;
		bvh.shapecast({intersectsBounds:q=>b&&q.intersectsBox(kutu),intersectsTriangle:t=>{if(t.closestPointToSegment(seg,tp,cp)<R-.03){b=false;return true;}return false;}});return b;}
	return{bvh,isin,zemin,it,bos,R,BOY,ADIM};
}
export function gezginKur(c,p0,yon0){
	const p=new T.Vector3(...p0),eski=new T.Vector3(),hiz=new T.Vector3(),hedef=new T.Vector3(),guvenli=p.clone();
	const g={p,yaw:-yon0*Math.PI/180,pitch:0,gx:0,gy:0,kos:false,yg:p0[1],vy:0,yol:0,sal:0,yurur:0,ADIM_HIZ:1.9,KOS_HIZ:4.4};
	const SU=-.6;
	g.isinla=(q,yon)=>{p.set(...q);const z=c.zemin(p.x,p.y,p.z,.8,2.5);if(z!==null)p.y=z;c.it(p);g.yg=p.y;g.vy=0;hiz.set(0,0,0);guvenli.copy(p);if(yon!==undefined){g.yaw=-yon*Math.PI/180;g.pitch=0;}};
	function adim(dx,dz){
		eski.copy(p);p.x+=dx;p.z+=dz;c.it(p);
		let z=c.zemin(p.x,p.y,p.z);// orta + dort yan: esik ve basamak kenarinda takilmasin
		for(const [a,b] of[[.16,0],[-.16,0],[0,.16],[0,-.16]]){const q=c.zemin(p.x+a,p.y,p.z+b);if(q!==null&&q>(z??-1e9)&&q-p.y<=c.ADIM)z=z===null?q:Math.max(z,q>z+.02&&q-z<.5?q:z);}
		if(z!==null&&z<SU){p.copy(eski);return false;}
		if(z!==null&&z>p.y+.02){const eg=(z-p.y)/Math.max(.02,Math.hypot(p.x-eski.x,p.z-eski.z));
			const kay=p.y;p.y=z;if(!c.bos(p)){p.copy(eski);p.y=kay;return false;}
			if(eg>40){p.copy(eski);p.y=kay;return false;}}
		else if(z!==null&&z>p.y-.5){p.y=z;g.vy=0;}
		else g.hava=true;
		return true;
	}
	g.guncelle=dt=>{
		const l=Math.hypot(g.gx,g.gy),k=l>1?1/l:1,s=Math.sin(g.yaw),cc=Math.cos(g.yaw),H=g.kos?g.KOS_HIZ:g.ADIM_HIZ;
		const f=g.gy*k*H,y=g.gx*k*H;hedef.set(-s*f+cc*y,0,-cc*f-s*y);hiz.lerp(hedef,1-Math.exp(-dt*(l>.01?9:12)));if(l<.01&&hiz.lengthSq()<1e-4)hiz.set(0,0,0);
		g.hava=false;let dx=hiz.x*dt,dz=hiz.z*dt;const L=Math.hypot(dx,dz),n=Math.max(1,Math.ceil(L/.07)),bx=p.x,bz=p.z;
		for(let i=0;i<n;i++){if(L<1e-6&&g.vy===0&&!g.dus)break;if(!adim(dx/n,dz/n)){if(!adim(dx/n,0))adim(0,dz/n);}}
		if(g.hava||g.dus){g.vy-=9.8*dt;p.y+=g.vy*dt;const z=c.zemin(p.x,p.y,p.z,.6,.5);g.dus=true;if(z!==null&&z>=p.y-.02&&z>SU){p.y=z;g.vy=0;g.dus=false;}
			if(p.y<guvenli.y-9||p.y<SU-1.5){p.copy(guvenli);g.vy=0;g.dus=false;g.yg=p.y;}}
		else if(p.distanceToSquared(guvenli)>.25&&c.bos(p))guvenli.copy(p);
		const yol=Math.hypot(p.x-bx,p.z-bz);g.yol+=yol;const v=yol/Math.max(dt,1e-3);g.yurur+=((v>.3?1:0)-g.yurur)*(1-Math.exp(-dt*7));
		g.yg+=(p.y-g.yg)*(1-Math.exp(-dt*(p.y>g.yg?11:14)));if(Math.abs(p.y-g.yg)>1.2)g.yg=p.y;
		return v;
	};
	g.kamera=(kam,salinim=1)=>{const f=g.yol*Math.PI/.72;kam.position.set(p.x,g.yg+1.65+Math.sin(f*2)*.011*g.yurur*salinim,p.z);kam.position.x+=Math.cos(g.yaw)*Math.sin(f)*.010*g.yurur*salinim;kam.position.z-=Math.sin(g.yaw)*Math.sin(f)*.010*g.yurur*salinim;kam.rotation.set(g.pitch,g.yaw,Math.sin(f)*.0012*g.yurur*salinim,'YXZ');};
	return g;
}
