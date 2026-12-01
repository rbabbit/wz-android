function attachPickerDrag(list) {
  const win=list.ownerDocument.defaultView;
  let drag=null,ignoreClick=false,frame=0,speed=0,last=0;
  list.style.setProperty('touch-action','none','important');
  function stop(){if(frame)win.cancelAnimationFrame(frame);frame=0;speed=0;}
  function move(event){
    if(!drag||event.pointerId!==drag.id)return;
    const distance=drag.y-event.clientY;
    if(!drag.moved&&Math.abs(distance)>7&&Math.abs(distance)>=Math.abs(event.clientX-drag.x)){
      drag.moved=true;list.setPointerCapture(event.pointerId);
    }
    if(!drag.moved)return;
    list.scrollTop=drag.scroll+distance;
    const dt=event.timeStamp-drag.time;if(dt>0)speed=(drag.previousY-event.clientY)/dt;
    drag.previousY=event.clientY;drag.time=event.timeStamp;
    event.preventDefault();
  }
  function coast(time){
    frame=0;if(!list.isConnected||!list.clientHeight)return;
    const elapsed=Math.max(0,time-last),dt=Math.min(32,elapsed);last=time;const before=list.scrollTop;
    list.scrollTop+=speed*dt;speed*=Math.pow(.92,elapsed/16);
    if(Math.abs(speed)>.02&&Math.abs(list.scrollTop-before)>.1)frame=win.requestAnimationFrame(coast);
  }
  list.addEventListener('pointerdown',event=>{
    if(!event.isPrimary||event.button!==0)return;stop();ignoreClick=false;
    drag={id:event.pointerId,x:event.clientX,y:event.clientY,previousY:event.clientY,time:event.timeStamp,scroll:list.scrollTop,moved:false};
  });
  list.addEventListener('pointermove',move,{passive:false});
  list.addEventListener('pointerup',event=>{
    if(!drag||event.pointerId!==drag.id)return;move(event);
    const moved=drag.moved;drag=null;if(!moved)return;
    ignoreClick=true;event.preventDefault();speed=Math.max(-2,Math.min(2,speed));last=win.performance.now();frame=win.requestAnimationFrame(coast);
  },{passive:false});
  list.addEventListener('pointercancel',()=>{if(drag?.moved)ignoreClick=true;drag=null;stop();});
  list.addEventListener('click',event=>{if(ignoreClick){event.preventDefault();event.stopImmediatePropagation();ignoreClick=false;}},true);
  return true;
}
