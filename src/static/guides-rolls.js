(function(){
  var f=document.querySelector('[data-rolls]');if(!f)return;
  var out=f.querySelector('.gd-out'),b=out.querySelector('b'),s=out.querySelector('span');
  function count(){
    var v={},ok=true;
    f.querySelectorAll('input').forEach(function(i){v[i.name]=parseFloat(i.value);if(!(v[i.name]>=+i.min&&v[i.name]<=+i.max))ok=false});
    if(!ok){b.textContent='';s.textContent=f.dataset.bad;return}
    var cut=v.height*12+4;if(v.repeat)cut=Math.ceil(cut/v.repeat)*v.repeat;
    var per=Math.floor(v.roll_l*12/cut),strips=Math.ceil(v.width*12/v.roll_w);
    if(per<1){b.textContent='';s.textContent=f.dataset.long;return}
    var r=Math.ceil(strips/per),area=Math.ceil(v.width*v.height/(v.roll_w/12*v.roll_l));
    b.textContent=r;
    s.textContent=f.dataset.out.replace('{strips}',strips).replace('{per}',per).replace('{rolls}',r).replace('{area}',area);
  }
  f.addEventListener('input',count);
  f.addEventListener('submit',function(e){e.preventDefault()});
  count();
})();
