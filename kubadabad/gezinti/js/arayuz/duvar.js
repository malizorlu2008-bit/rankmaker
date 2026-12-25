// Acilistaki cini duvari: yukleme ilerledikce sirsiz levhalar alttan yukari sirlanir.
const A=.3536,YILDIZ=(c,x,y,p)=>{ // sekiz koseli yildiz yolu
	const r=p/2,a=A*p,b=r-a;
	[[0,-r],[b,-a],[a,-a],[a,-b],[r,0],[a,b],[a,a],[b,a],[0,r],[-b,a],[-a,a],[-a,b],[-r,0],[-a,-b],[-a,-a],[-b,-a]].forEach(([u,v],i)=>i?c.lineTo(x+u,y+v):c.moveTo(x+u,y+v));c.closePath();};
export function duvar(tuval,url,sakin){
	const c=tuval.getContext('2d');let img=null,P=100,W=0,H=0,birim=[],oran=0,raf=0,ox=0,oy=0,dpr=1;
	const im=new Image();im.onload=()=>{img=im;ciz();};im.src=url;
	function kur(){
		const k=tuval.parentElement.getBoundingClientRect();if(!k.width||!k.height)return;
		dpr=Math.min(2,devicePixelRatio||1);W=k.width;H=k.height;tuval.width=Math.round(W*dpr);tuval.height=Math.round(H*dpr);
		P=Math.max(92,H/4,Math.min(190,W/3.4,H/2.6));ox=(W/2)%P;oy=H-P*.5; // alt sira tam yildizla baslar
		const eski=new Map(birim.map(b=>[b.i+','+b.j+b.t,b.a]));birim=[];
		for(let j=-1;oy-j*P>-P;j++)for(let i=-1;ox+(i-1)*P<W;i++)for(const t of 'yh'){
			const y=oy-j*P-(t==='h'?P/2:0),x=ox+i*P+(t==='h'?P/2:0);
			const h=Math.sin(i*12.9+j*78.2+(t==='h'?3:0))*43758.5;birim.push({i,j,t,x,y,s:(H-y)/(H+P)+.16*(h-Math.floor(h)),a:eski.get(i+','+j+t)||0});}
		const m=Math.max(...birim.map(b=>b.s)),n=Math.min(...birim.map(b=>b.s));birim.forEach(b=>b.s=.03+.95*(b.s-n)/(m-n));ciz();}
	function resim(b,alfa){ // gorselde yildiz merkezleri: x tam sayi, y yarim ; 6x4 adim
		const q=img.width/6,si=((b.i%6)+6)%6,sj=(((3-b.j)%4)+4)%4;let u=si,v=sj+.5;if(b.t==='h'){u+=.5;v-=.5;}
		c.globalAlpha=alfa;for(const du of[-6,0,6])for(const dv of[-4,0,4]){const X=b.x-(u+du)*P,Y=b.y-(v+dv)*P;if(X<b.x+P/2&&X+6*P>b.x-P/2&&Y<b.y+P/2&&Y+4*P>b.y-P/2)c.drawImage(img,0,0,img.width,img.height,X,Y,6*P+.4,4*P+.4);}
		c.globalAlpha=1;}
	function ciz(){
		raf=0;if(!W)return kur();c.setTransform(dpr,0,0,dpr,0,0);c.fillStyle='#bfae97';c.fillRect(0,0,W,H);let suren=false;
		for(const b of birim){ // sirsiz govde
			if(b.t!=='y')continue;c.beginPath();YILDIZ(c,b.x,b.y,P*.965);c.fillStyle='#d8ccb9';c.fill();}
		for(const b of birim){
			const hedef=oran>=b.s?1:0;if(b.a<hedef){b.a=sakin?1:Math.min(1,b.a+.06);if(b.a<1)suren=true;}
			if(!b.a||!img)continue;c.save();c.beginPath();
			if(b.t==='y')YILDIZ(c,b.x,b.y,P*1.004);
			else{c.rect(b.x-P/2,b.y-P/2,P,P);c.clip();c.beginPath();c.rect(b.x-P*2,b.y-P*2,P*4,P*4);for(const[u,v]of[[-.5,-.5],[.5,-.5],[-.5,.5],[.5,.5]])YILDIZ(c,b.x+u*P,b.y+v*P,P);}
			c.clip('evenodd');resim(b,b.a);c.restore();}
		if(suren)iste();}
	const iste=()=>{raf||(raf=requestAnimationFrame(ciz));};
	const g=new ResizeObserver(kur);g.observe(tuval.parentElement);
	return{oran(o){if(o>oran){oran=o;iste();}},kapat(){g.disconnect();cancelAnimationFrame(raf);birim=[];tuval.width=tuval.height=1;}};
}
