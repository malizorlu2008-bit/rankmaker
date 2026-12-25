// Gorunen joystick: motor.gez(dx sag+, dy ileri+), kenara dayaninca kosu.
export function joystick(kok,topuz,{gez,kos}){
	let id=null,kosu=false;const bitir=()=>{id=null;kok.classList.remove('tut','kos');topuz.style.transform='';gez(0,0);if(kosu){kosu=false;kos(false);}};
	const oyna=e=>{const r=kok.getBoundingClientRect(),R=r.width*.36;let x=(e.clientX-r.left-r.width/2)/R,y=(e.clientY-r.top-r.height/2)/R;const n=Math.hypot(x,y),dis=n>1.25;
		if(n>1){x/=n;y/=n;}topuz.style.transform=`translate(${x*R}px,${y*R}px)`;const m=Math.min(1,n),o=m<.12?0:(m-.12)/.88/Math.max(m,1e-6);gez(x*o,-y*o);if(dis!==kosu){kosu=dis;kok.classList.toggle('kos',dis);kos(dis);}};
	kok.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(id!==null)return;id=e.pointerId;kok.setPointerCapture(id);kok.classList.add('tut');oyna(e);});
	kok.addEventListener('pointermove',e=>{e.stopPropagation();if(e.pointerId===id)oyna(e);});
	for(const t of['pointerup','pointercancel','lostpointercapture'])kok.addEventListener(t,e=>{e.stopPropagation();if(e.pointerId===id)bitir();});
	for(const t of['touchstart','touchmove','contextmenu'])kok.addEventListener(t,e=>e.preventDefault(),{passive:false});
	addEventListener('blur',()=>id!==null&&bitir());return{birak:()=>id!==null&&bitir()};
}
