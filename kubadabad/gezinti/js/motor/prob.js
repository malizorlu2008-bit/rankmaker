// Oda basina yansima kubu: kare basina bir yuz, bitince takas
import {T} from './golge.js';
export function probKur(r,sahne,ortak,gorunumAyarla){
	let boy=128,enCok=10;const havuz=[];let is=null;const kuyruk=[];const kam=new T.CubeCamera(.05,900,new T.WebGLCubeRenderTarget(8));kam.coordinateSystem=T.WebGLCoordinateSystem;kam.updateCoordinateSystem();
	const siyah=new T.CubeTexture(Array.from({length:6},()=>{const c=document.createElement('canvas');c.width=c.height=1;return c;}));siyah.needsUpdate=true;
	const yeni=()=>{const i=havuz.findIndex(h=>h.width===boy);if(i>=0)return havuz.splice(i,1)[0];while(havuz.length)havuz.pop().dispose();return new T.WebGLCubeRenderTarget(boy,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,colorSpace:T.LinearSRGBColorSpace});};
	const sahip=[];
	const P={siyah,
		ayar(b,n){if(b!==boy){boy=b;P.gecersiz();}enCok=n;},
		iste(o,once){if(o.probHazir||is?.oda===o||!o.prob||!o.yuklu)return;const i=kuyruk.indexOf(o);if(i>=0){if(!once)return;kuyruk.splice(i,1);}once?kuyruk.unshift(o):kuyruk.push(o);},
		gecersiz(){kuyruk.length=0;if(is){is.rt.dispose();is=null;}for(const o of sahip)o.probHazir=false;},
		bosalt(){kuyruk.length=0;is=null;havuz.length=0;for(const o of sahip){o.u.uProbV.value=0;o.u.uProb.value=siyah;o.rt=null;o.probHazir=false;}sahip.length=0;},
		get mesgul(){return !!is||kuyruk.length>0;},
		adim(dt,simdi){
			for(const o of sahip)if(o.u.uProbV.value<1&&o.rt)o.u.uProbV.value=Math.min(1,o.u.uProbV.value+dt*2.5);
			if(!is){const o=kuyruk.shift();if(!o||o.probHazir)return false;is={oda:o,rt:yeni(),yuz:0};}
			const {oda,rt,yuz}=is;kam.position.set(...oda.prob);kam.updateMatrixWorld(true);
			const geri=gorunumAyarla(oda),e=r.getRenderTarget(),ae=r.shadowMap.autoUpdate;
			ortak.uProbda.value=1;rt.texture.generateMipmaps=yuz===5;r.setRenderTarget(rt,yuz);r.clear();r.render(sahne,kam.children[yuz]);r.setRenderTarget(e);ortak.uProbda.value=0;geri();
			if(++is.yuz===6){
				if(oda.rt)havuz.push(oda.rt);oda.rt=rt;oda.probHazir=true;oda.u.uProb.value=rt.texture;oda.u.uProbBoy.value=boy;oda.probZaman=simdi;if(!sahip.includes(oda))sahip.push(oda);is=null;
				while(sahip.length>enCok){sahip.sort((a,b)=>(a.sonGorus||0)-(b.sonGorus||0));const s=sahip.find(x=>x!==oda);if(!s)break;sahip.splice(sahip.indexOf(s),1);s.u.uProbV.value=0;s.u.uProb.value=siyah;s.probHazir=false;havuz.push(s.rt);s.rt=null;}
			}
			return true;
		}};
	return P;
}
