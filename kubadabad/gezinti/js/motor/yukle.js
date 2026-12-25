import {T} from './golge.js';
import {GLTFLoader} from '../../vendor/GLTFLoader.js';
import {MeshoptDecoder} from '../../vendor/meshopt_decoder.module.js';
export function yukleyiciKur(kok){
	const url=u=>/^(blob:|data:|https?:)/.test(u)?u:kok+u;
	const gl=new GLTFLoader();gl.setMeshoptDecoder(MeshoptDecoder);
	async function al(u,dene=3){
		for(let i=1;;i++){try{const r=await fetch(url(u));if(!r.ok)throw Object.assign(new Error(u+' '+r.status),{yok:r.status===404});return r;}catch(e){if(e.yok||i>=dene)throw e;await new Promise(z=>setTimeout(z,500*i));}}
	}
	const ikili=async u=>{const r=await al(u);
		if(!/\.gz$/.test(u))return r.arrayBuffer();
		const b=await r.arrayBuffer(),x=new Uint8Array(b);return x[0]===31&&x[1]===139?new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():b;};
	const json=async u=>(await al(u)).json();
	const glb=async u=>gl.parseAsync(await ikili(u),'');
	// kucultme orani: 1, .5, .25
	async function doku(u,{srgb=false,tekrar=true,oran=1,mip=true,aniso=4}={}){
		const b=await (await al(u)).blob();let im;
		const o={colorSpaceConversion:'none',premultiplyAlpha:'none'};
		try{im=await createImageBitmap(b,o);
			if(oran<1&&im.width>256){const w=Math.max(256,Math.round(im.width*oran)),h=Math.max(1,Math.round(im.height*w/im.width));const k=await createImageBitmap(im,{...o,resizeWidth:w,resizeHeight:h,resizeQuality:'high'});im.close();im=k;}
		}catch(e){im=await new Promise((z,h)=>{const i=new Image();i.onload=()=>z(i);i.onerror=h;i.src=URL.createObjectURL(b);});}
		const t=new T.Texture(im);t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=tekrar?T.RepeatWrapping:T.ClampToEdgeWrapping;t.generateMipmaps=mip;t.minFilter=mip?T.LinearMipmapLinearFilter:T.LinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=aniso;t.needsUpdate=true;return t;
	}
	return{glb,json,ikili,doku,kok};
}
