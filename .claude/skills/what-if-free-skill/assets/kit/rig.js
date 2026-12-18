const canvas=document.querySelector('canvas'),c=canvas.getContext('2d'),I={},ink='#241b32',ivory='#fff3df',deg=Math.PI/180;
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x)),mix=(a,b,p)=>a+(b-a)*p;
function at(x,y,a=0,s=1,f=1){c.save();c.translate(x,y);c.rotate(a*deg);c.scale(s*f,s)}
function end(){c.restore()}
function fill(p,col,w=0,line=ink){if(col){c.fillStyle=col;c.fill(p)}if(w){c.strokeStyle=line;c.lineWidth=w;c.stroke(p)}}
function path(d,...args){fill(new Path2D(d),...args)}
function oval(x,y,w,h,...args){let p=new Path2D;p.ellipse(x,y,w,h,0,0,7);fill(p,...args)}
function line(x,y,u,v,w,col){path('M'+x+' '+y+'L'+u+' '+v,null,w,col)}
function grad(x,y,u,v,...cols){let g=c.createLinearGradient(x,y,u,v);cols.forEach((s,i)=>g.addColorStop(i/(cols.length-1),s));return g}
function img(n,x,y,w,f=1){at(x,y,0,1,f);c.drawImage(I[n],-w/2,-w*9/32,w,w*9/16);end()}
function rand(i){let k=Math.sin(i*147.766+51.32)*41654;return k-Math.floor(k)}
function sky(t){
 c.fillStyle=grad(0,0,0,450,'#635791','#e48792','#ffd390','#ffedf0');c.fillRect(0,0,1280,720)
 for(let i=0;i<37;i++){
 let x=rand(i)*1500-160+t*(i%3+1),y=rand(i+500)*260
 for(let j=0;j<15;j++)oval(x+rand(i*32+j)*177,y+rand(i*66+j)*14,8+rand(j)*60,1+rand(i+j)*7,'#ffce962e')
 }
 oval(320,215,55,55,'#fff4c1')
}
function set(n,t){
 sky(t);if(n==='school')img('plane',90+t*133,72-t*9,145)
 img(n,640,360,1280)
 let g=c.createRadialGradient(307,206,5,307,206,610);g.addColorStop(0,'#ffb05769');g.addColorStop(1,'#ec817500')
 c.fillStyle=g;c.fillRect(0,0,1280,720)
 c.fillStyle=grad(0,240,0,720,'#78538a12','#563e7938','#25184180');c.fillRect(0,0,1280,720)
}
const cast={
 ash:['#35aaa9','#175376','#fcf4e7','#c1b5cd','#303453','#ffcd6f'],
 brick:['#e35b46','#902f48','#ebc0a6','#aa7073','#39324a','#f6d5a1'],
 plum:['#a375c6','#5b427e','#e4e4ff','#9394be','#34304e','#eaf6ff'],
 moss:['#80a955','#375a52','#a5765c','#754455','#313748','#ffdf97']
}
// lean, crouch, head, far elbow + hand, near elbow + hand, far knee + foot, near knee + foot
const poses={
 idle:[0,0,0,37,-39,46,0,-35,-40,-32,4,22,70,27,143,-23,70,-30,143],
 guard:[9,12,-5,65,-52,101,-99,4,-39,36,-86,57,55,72,131,-24,64,-68,131],
 load:[28,45,-19,82,-40,112,-80,-55,-38,-17,-54,72,38,74,98,-21,46,-88,98],
 dash:[46,45,-31,119,-48,153,-88,-22,-50,-84,-74,75,19,106,98,-58,38,-137,54],
 jab:[22,22,-10,114,-98,185,-111,13,-26,52,-77,69,48,98,121,-40,55,-94,121],
 cross:[31,28,-14,67,-13,97,-61,96,-87,175,-98,72,46,103,115,-46,49,-114,115],
 block:[-5,26,12,55,-76,44,-150,29,-60,40,-131,68,39,83,117,-18,58,-71,117],
 duck:[50,84,-30,107,-10,146,-43,24,-8,77,-38,73,0,94,59,-8,51,-88,59],
 hit:[-32,24,-18,17,-20,54,-51,-95,-31,-126,12,52,51,84,119,-19,65,-75,119],
 kick:[-24,8,17,35,-51,74,-88,-96,-54,-126,-4,11,70,-19,135,75,-41,150,-92],
 coil:[-13,14,1,48,-53,79,-107,-42,-37,-14,-86,6,64,-34,129,65,-25,32,48],
 fly:[-44,31,-8,5,-53,57,-81,-110,-35,-137,24,76,22,126,80,2,73,73,117],
 down:[42,89,-4,105,2,134,58,26,0,70,58,70,-6,82,54,-17,53,-89,54],
 jump:[17,36,-7,88,-112,139,-152,-42,-52,-75,-4,74,-15,93,54,-55,46,-123,4],
 bump:[4,0,-1,71,-60,132,-62,-37,-37,-22,8,21,70,31,143,-20,70,-30,143]
}
function face(id,m,t,skin,shade,accent){
 const tough=id==='brick'||id==='moss',r=tough?48:54
 at(0,0,0,r/54)
 oval(0,0,54,54,grad(-38,-44,29,38,'#fff0d4',skin,skin),3.3)
 path('M-50 -20 Q-39 26 -9 30 Q29 41 53 1 C50 69 -47 74 -50 -20Z',shade)
 path('M-49 -15 Q-41 -45 -10 -51',null,2.1,'#fff3ca')
 if(tough){
 path('M-51 4 Q-63 -18 -49 -40 L-54 -53 L-34 -50 L-38 -65 L-13 -58 L-4 -69 L9 -60 Q50 -68 54 -27 Q22 -16 -11 -30 L-23 -12 L-31 -15 L-36 10Z','#38273a',3)
 path('M-50 -45L-34 -41L-37 -53L-3 -47L-13 -55Q25 -51 39 -42L-6 -40Z','#684052')
 oval(-34,9,10,13,skin,2);path('M-39 10Q-34 0 -30 11',null,1.6)
 }else{
 path('M-52 -10Q-79 -19 -92 -5Q-74 -7 -50 0L-91 20Q-67 22 -44 8Z',accent,2.5)
 path('M-54 -10 Q-3 -27 52 -20L48 -34 Q-10 -39 -51 -23Z',accent,2.2)
 path('M-51 -20Q-13 -33 48 -31',null,1.4,ivory)
 }
 at(17,4)
 let hurt=m==='hurt',mad=m==='mad',wide=m==='shock',closed=hurt||m==='closed'||(t%3.74<.09)
 for(let s of [-1,1]){
 at(16*s,0,0,s===1?.9:1,s)
 if(closed)path('M-7 2Q0 6 7 1',null,2.8)
 else{oval(-1,1,4.7,wide?9:mad?5:7,ink);oval(-2,-1,1.48,1.8,ivory)}
 path(mad?'M-9 -7L9 -15':hurt?'M-8 -11L8 -6':wide?'M-7 -15Q-1 -23 9 -17':'M-8 -12Q1 -14 9 -12',null,3.3)
 end()}
 if(m==='smile'||m==='closed')path('M-9 17Q1 26 11 14',null,2.6)
 else if(wide)oval(1,19,4,6,ink)
 else if(hurt)path('M-11 20Q-1 11 10 17L8 22L-9 24Z',ivory,2)
 else path('M-6 19Q0 17 7 19',null,2.4)
 end();end()
}
poses.greet=poses.bump.slice();poses.greet[6]=-38;poses.greet[5]=129;poses.greet[4]=-48
function fighter(id,x,ground,dir,s,p,m,t,air=0,roll=0){
 let [shirt,dark,skin,shade,pants,accent]=cast[id],big=id==='brick'||id==='moss',b=big?1.22:1
 at(x,ground,0,s,dir);at(0,1,-4,1,dir);oval(127,2,177,10,'#26183845');end()
 oval(14,1,121,12,'#29173244');oval(0,1,86,6,'#21153255')
 at(0,-160+p[1]-air,roll)
 function bone(x,y,u,v,r,q,col,sh){
 let l=Math.hypot(u-x,v-y);at(x,y,Math.atan2(y-v,x-u)/deg+90)
 let d='M-'+r+' 0 Q0 '+(-r*1.62)+' '+r+' 0 L'+q+' '+l+' q-'+q+' '+(q*1.63)+' -'+2*q+' 0Z'
 path(d,col,2.6);path('M-'+(r-1)+' 0L-'+(q-1)+' '+l+'Q0 '+(l+q)+' '+(q*.8)+' '+l+' L-'+q*.35+' '+(l*.75)+'Z',sh)
 line(r*.7,2,q*.78,l*.55,1.65,'#ffe4b688');end()
 }
 for(let j of [11,15]){
 let [a,h,u,v]=p.slice(j,j+4),k=j===11?13:-13
 bone(k,-3,a,h,23*b,17*b,pants,'#201e39')
 bone(a,h,u,v,17*b,12*b,pants,'#201e39')
 line(a+9,h+4,u+7,v-5,3,shirt)
 at(u,v,v<0?-52:0)
 path('M-14 -9L9 -9Q13 2 29 3Q40 5 37 16L-16 16Z',ivory,2.7)
 path('M-15 1L6 8L28 4L14 13L-16 12Z',dark)
 line(-15,13,36,13,3,ink);line(7,0,14,-3,2,ink);end()
 }
 let a=p[0]*deg,X=84*Math.sin(a),Y=-84*Math.cos(a)
 function arm(j,k){
 let [u,v,h,l]=p.slice(j,j+4)
 bone(X+k*b,Y,u,v,16*b,11*b,skin,shade);bone(u,v,h,l,13*b,9*b,skin,shade)
 bone(X+k*b,Y,mix(X+k*b,u,.52),mix(Y,v,.52),18*b,16*b,shirt,dark)
 at(h,l,Math.atan2(l-v,h-u)/deg,b)
 path('M-19 -11L-4 -12L-4 12L-19 11Z',accent,2)
 path('M-7 -13Q6 -20 15 -12Q21 -1 15 11Q11 17 -7 12Z',skin,2.5)
 path('M-6 6Q2 13 16 4L13 12L-5 11Z',shade)
 path('M-7 0Q8 -5 7 6L-3 9M11 -10L16 -9M12 -4L17 -3',null,1.65);end()
 }
 arm(3,19)
 at(0,0,p[0]);c.scale(b,1)
 path('M-31 4Q-25 -26 -41 -76Q-45 -96 -13 -101L14 -101Q44 -94 37 -72L30 -24L34 5Q3 13 -31 4Z',shirt,3)
 path('M-35 -78L-6 -40L-16 -36L14 -18L-11 -19L28 -1L-30 3L-26 -37Z',dark)
 path('M-30 -12Q0 -4 31 -12L33 3Q2 11 -30 4Z',pants,2)
 path('M-17 -104L0 -76L20 -101',dark,4,accent)
 path('M-29 -16L-10 -14L-20 -12M26 -33L14 -22L28 -28',null,1.2,dark);path('M8 -55L23 -65L19 -55L4 -45Z',accent)
 path('M-20 -102Q-2 -76 22 -100L16 -122H-18Z',shade,2.5)
 c.scale(1/b,1);c.translate(0,-146);c.rotate(p[2]*deg);face(id,m,t,skin,shade,accent);end()
 arm(7,-21);end();end()
}
