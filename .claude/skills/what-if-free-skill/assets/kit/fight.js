function state(actor,t){
 let k=actor.keys,i=Math.max(0,k.findLastIndex(v=>v[0]<=t)),a=k[i],b=k[i+1]||a,q=ease((t-a[0])/(b[0]-a[0]||1))
 let p=poses[a[2]].map((v,j)=>mix(v,poses[b[2]][j],q))
 p[1]+=Math.sin(t*5+actor.dir)*2;p[2]+=Math.sin(4*t)*1.5
 if(story.walkOut&&t>35&&t<36.28){
 let phase=(t-35)*Math.PI*3.125,amp=Math.sin((t-35)/1.28*Math.PI)
 for(let j of [11,15]){
 let step=phase+(j===11?0:Math.PI)
 p[j]+=amp*28*Math.sin(step);p[j+2]+=amp*54*Math.sin(step);p[j+3]-=amp*38*Math.max(0,Math.cos(step))
 }
 p[1]-=amp*9*Math.abs(Math.sin(phase))
}
return [actor.id,mix(a[1],b[1],q),571,actor.dir,actor.size,p,k.slice(0,i+1).reverse().find(v=>v[3])[3],t,mix(a[4]||0,b[4]||0,q),mix(a[5]||0,b[5]||0,q)]
}
function burst(x,y,q,s){
 at(x,y,0,s);c.globalAlpha=1-q
 for(let i=0;i<26;i++){
 at(0,0,i*137);let L=(.4+rand(i))*112
 path('M'+(q*L)+' 0l'+(L*(1-q)+24)+' -4l-35 7Z',i%3?'#fff4c3':'#ff9d47');end()}
 oval(0,0,23+q*108,23+q*103,null,(1-q)*5,ivory);end()
}
function draw(t){
 c.setTransform(1.5,0,0,1.5,0,0);c.lineCap=c.lineJoin='round'
 let i=story.shots.findLastIndex(v=>v[0]<=t),[start,x,y,z,u,v,w,n,a=0]=story.shots[i],q=clamp((t-start)/((story.shots[i+1]?.[0]||story.duration)-start))
 let shake=0
 for(let [h,X,Y,s] of story.hits)if(t>=h)shake+=s*13*Math.exp((h-t)*16)
 let zoom=mix(z,w,q),cx=mix(x,u,q),cy=mix(y,v,q),r=a*deg
 const W=(640*Math.cos(r)+360*Math.abs(Math.sin(r)))/zoom,H=(360*Math.cos(r)+640*Math.abs(Math.sin(r)))/zoom
 at(640,360,a,zoom);c.translate(-Math.max(W,Math.min(1280-W,cx+shake*Math.sin(t*134))),-Math.max(H,Math.min(720-H,cy+shake*Math.cos(t*151))))
 set(n,t)
 if(n==='school' && story.traffic!==false){
 for(let [name,X,Y,L,f] of [['bus',-270+t*672,511,643,1],['car',1740-t*812,558,416,-1]]){
 oval(X,Y+L*.13,L*.48,14,'#23193999');img(name,X,Y,L,f)}
 }else{
 for(let [h,X,D] of story.dust||[]){
 let f=(t-h)/.74;if(f<0||f>=1)continue
 at(X,568,0,1,D);c.globalAlpha=.52*(1-f)
 for(let j=0;j<21;j++)oval(60-f*257*rand(j),-f*rand(j+12)*75,6+f*35,3+f*22,'#ffd0a785');end()}
 for(let [h,X,Y,d] of story.arcs||[]){
 let f=(t-h+.16)/.35;if(f<0||f>1)continue
 at(X,Y,55-108*ease(f),1,d);c.globalAlpha=Math.sin(f*Math.PI)*.83
 path('M188 -5 Q214 111 15 189 Q193 104 188 -5','#ffefcc')
 path('M201 8 Q210 105 78 172',null,2,'#fff');end()
 }
 for(let [id,x,y,width,dir,begin,stop] of story.props||[])if(t>=begin&&t<stop)img(id,x,y,width,dir)
 for(let A of story.actors.slice().reverse()){
 let st=state(A,t),dx=st[1]-state(A,t-.06)[1]
 if(Math.abs(dx)>18)for(let j=1;j<=2;j++){at(-dx*j*.77,0);c.globalAlpha=.22/j;fighter(...st);end()}
 fighter(...st)}
 for(let [h,X,Y,s] of story.hits)if(t>=h&&t<h+.28)burst(X,Y,(t-h)/.28,s)
 }
 end()
 if(shake>9){c.fillStyle='#fff8c938';c.fillRect(0,0,1280,720)}
 let speed=Math.max(0,...(story.speed||[]).map(h=>clamp(1-Math.abs(t-h)*2.5)))
 if(speed>0){at(640,360);c.globalAlpha=speed*.55;for(let j=0;j<104;j++){
 at(0,0,j*137.5);let L=290+rand(j+Math.floor(t*15))*397;path('M'+L+' 0L810 -4L810 5Z','#fff4dc');end()}end()}
 let g=c.createRadialGradient(640,348,200,640,354,776);g.addColorStop(0,'#45285600');g.addColorStop(1,'#24133570');c.fillStyle=g;c.fillRect(0,0,1280,720)
 for(let j=0;j<55;j++)oval((rand(j)*1350+t*(7+j%6))%1350,rand(j+1)*720+10*Math.sin(j+t),rand(j)*2.1,.96,'#ffeab67a')
}

