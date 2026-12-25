import cv2,numpy as np
def go(src,ang,ppm,org,ext,out,S=22):
    im=cv2.imread(src);a=np.radians(ang);c,s=np.cos(a),np.sin(a)
    # local (x right,y down metres) -> src px
    W=int(ext[0]*S);H=int(ext[1]*S)
    M=np.array([[c*ppm/S,-s*ppm/S,org[0]],[s*ppm/S,c*ppm/S,org[1]]],float)
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
    for i in range(0,int(ext[0])+1):
        col=(60,60,230) if i%5==0 else (235,215,190)
        o[:,min(i*S,W-1)]=np.minimum(o[:,min(i*S,W-1)],col)
        if i%5==0: cv2.putText(o,str(i),(i*S+2,12),0,.45,(0,0,255),1)
    for i in range(0,int(ext[1])+1):
        col=(60,60,230) if i%5==0 else (235,215,190)
        o[min(i*S,H-1)]=np.minimum(o[min(i*S,H-1)],col)
        if i%5==0: cv2.putText(o,str(i),(2,i*S+12),0,.45,(0,0,255),1)
    cv2.imwrite(out,o)
go('src/im-005.jpg',13.8,8.6,(178,3),(79,56),'work/g1.png')
go('src/im-015.jpg',-11.8,12.03,(423,143),(34,30),'work/g2.png',44)
