// Klavye, fare, dokunma. Tuval ustundeki dokunma = bakis; kisa dokunma = secme
export function girdiKur(tuval,{bak,sec,tus}){
	const P=new Map();let has=1,kilit=false;const basili=new Set();
	const dn=e=>{tuval.focus?.({preventScroll:true});if(e.pointerType==='mouse'&&e.button!==0)return;P.set(e.pointerId,{x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t:performance.now(),yol:0,fare:e.pointerType==='mouse'});try{tuval.setPointerCapture(e.pointerId);}catch{}if(e.cancelable)e.preventDefault();};
	const mv=e=>{if(kilit){bak(e.movementX,e.movementY,has);return;}const q=P.get(e.pointerId);if(!q)return;const dx=e.clientX-q.x,dy=e.clientY-q.y;q.x=e.clientX;q.y=e.clientY;q.yol+=Math.abs(dx)+Math.abs(dy);if(P.keys().next().value===e.pointerId)bak(dx*(q.fare?1:1.55),dy*(q.fare?1:1.55),has);};
	const up=e=>{const q=P.get(e.pointerId);if(!q)return;P.delete(e.pointerId);if(e.type==='pointerup'&&q.yol<(q.fare?6:14)&&performance.now()-q.t<450)sec(e.clientX,e.clientY);};
	const tek=e=>{if(kilit&&e.button===0){const r=tuval.getBoundingClientRect();sec(r.left+r.width/2,r.top+r.height/2);}};
	const YON={KeyW:'i',ArrowUp:'i',KeyS:'g',ArrowDown:'g',KeyA:'l',KeyD:'r',ArrowLeft:'dl',ArrowRight:'dr',ShiftLeft:'k',ShiftRight:'k',KeyQ:'dl',KeyE:'dr'};
	const kd=e=>{if(e.ctrlKey||e.metaKey||e.altKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName||''))return;const y=YON[e.code];if(!y)return;if(e.code.startsWith('Arrow')&&e.target?.closest?.('[role=dialog],dialog'))return;if(e.type==='keydown')basili.add(y);else basili.delete(y);if(e.code.startsWith('Arrow'))e.preventDefault();tus(basili);};
	const bos=()=>{basili.clear();P.clear();tus(basili);};
	tuval.style.touchAction='none';
	const L=[[tuval,'pointerdown',dn],[tuval,'pointermove',mv],[tuval,'pointerup',up],[tuval,'pointercancel',up],[tuval,'click',tek],[tuval,'contextmenu',e=>e.preventDefault()],[window,'keydown',kd],[window,'keyup',kd],[window,'blur',bos],[document,'pointerlockchange',()=>{kilit=document.pointerLockElement===tuval;}]];
	for(const [o,a,f] of L)o.addEventListener(a,f,{passive:false});
	return{basili,hassasiyet(f){has=f;},kilitle(){if(document.pointerLockElement)document.exitPointerLock();else tuval.requestPointerLock?.()?.catch?.(()=>{});}};
}
