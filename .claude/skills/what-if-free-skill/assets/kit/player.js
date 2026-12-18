const slider=document.querySelector('input'),out=document.querySelector('output')
function show(f){draw(f/30);slider.value=f;out.value=(f/30).toFixed(2)}
async function main(){
 await Promise.all(['school','roof','low','bus','car','plane','classroom','hall','locker','desk','bench','books','bag'].map(n=>{let im=I[n]=new Image;im.src=n+'.png';return im.decode()}))
 const frames=new URLSearchParams(location.search).get('frames')
 if(frames){
 for(let f of await (await fetch('queue.json')).json()){
 show(+f)
 let blob=await new Promise(ok=>canvas.toBlob(ok,'image/jpeg',.975))
 await fetch('/'+f,{method:'POST',body:blob})
 }return}
 slider.max=story.duration*30-1;let run=false,start=0;show(0)
 function play(){if(!run)return;show(Math.floor((performance.now()-start)*.03)%(story.duration*30));requestAnimationFrame(play)}
 document.querySelector('button').onclick=()=>{run=!run;start=performance.now()-slider.value*1000/30;if(run)play()}
 slider.oninput=()=>{run=false;show(+slider.value)}
}
main().catch(e=>{out.value=e;fetch('/error',{method:'POST',body:String(e.stack)})})
