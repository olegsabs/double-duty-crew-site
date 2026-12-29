(function(){
  var box=document.querySelector('[data-hang]');if(!box)return;
  var EYE=57,ABOVE=8,SIDE=24,ROOM=96,d=box.dataset,form=box.querySelector('form');
  var yEl=box.querySelector('[data-y]'),xEl=box.querySelector('[data-x]'),xH=box.querySelector('[data-x-h]'),note=box.querySelector('[data-note]');
  var fig=box.querySelector('[data-fig]'),res=box.querySelector('.tl-res'),baseField=box.querySelector('[data-base]'),spanLabel=form.elements.span.parentNode.firstChild;
  function eighths(x){
    var n=Math.round(x*8),whole=Math.floor(n/8),part=n-whole*8;
    if(!part)return String(whole);
    var den=8;while(part%2===0){part/=2;den/=2}
    return (whole?whole+' ':'')+part+'/'+den;
  }
  function say(x){return eighths(x)+'"'+(d.cm==='1'?' ('+Math.round(x*2.54)+' см)':'')}
  function rect(c,x,y,w,h){return '<rect class="'+c+'" x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'"/>'}
  function count(){
    var v={},ok=true,over=form.elements.over.value==='base';
    baseField.hidden=!over;
    spanLabel.textContent=over?d.spanBase:d.spanWall;
    ['count','width','height','gap','drop','span','base'].forEach(function(k){
      var i=form.elements[k];v[k]=parseFloat(i.value);
      if((k!=='base'||over)&&!(v[k]>=+i.min&&v[k]<=+i.max))ok=false;
    });
    if(!over)v.base=0;
    v.count=Math.round(v.count);
    var row=v.count*v.width+(v.count-1)*v.gap;
    if(!ok||row>v.span){
      res.classList.add('tl-off');fig.hidden=true;yEl.textContent='';xEl.innerHTML='';xH.textContent='';
      note.textContent=ok?d.wide.replace('{row}',say(row)):d.bad;return;
    }
    res.classList.remove('tl-off');fig.hidden=false;
    var top=over?v.base+ABOVE+v.height:EYE+v.height/2,y=top-v.drop,left=(v.span-row)/2,pad=over?SIDE:0,wide=v.span+2*pad,items='',draw=rect('tl-wall',0,0,wide,ROOM);
    if(over)draw+='<rect class="tl-base" x="'+pad+'" y="'+(ROOM-v.base)+'" width="'+v.span+'" height="'+v.base+'" rx="2"/>';
    for(var i=0;i<v.count;i++){
      var x=left+i*(v.width+v.gap)+v.width/2;
      items+='<li>'+say(x)+'</li>';
      draw+=rect('tl-frame',pad+x-v.width/2,ROOM-top,v.width,v.height)+'<circle class="tl-nail" cx="'+(pad+x)+'" cy="'+(ROOM-y)+'" r="1.3"/>';
    }
    yEl.textContent=say(y);xEl.innerHTML=items;
    xH.textContent=over?d.x_base:d.x_wall;
    note.textContent=(over?d.rule_base:d.rule_wall)+(top>ROOM-6?' '+d.high:'');
    var svg=fig.querySelector('svg');
    svg.setAttribute('viewBox','0 0 '+wide+' '+ROOM);
    svg.innerHTML=draw+'<line class="tl-floor" x1="0" y1="'+ROOM+'" x2="'+wide+'" y2="'+ROOM+'"/>';
  }
  form.addEventListener('input',count);
  form.addEventListener('change',count);
  form.addEventListener('submit',function(e){e.preventDefault()});
  count();
})();
