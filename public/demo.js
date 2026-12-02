(function(){
  var demo=document.getElementById('demo'),b=document.getElementById('b'),bar=document.getElementById('bar');
  function set(f){f=Math.max(0,Math.min(1,f));b.style.clipPath='inset(0 0 0 '+(f*100)+'%)';bar.style.left=(f*100)+'%'}
  set(0.5);
  function mv(e){var r=demo.getBoundingClientRect();set((e.clientX-r.left)/r.width)}
  demo.addEventListener('pointerdown',function(e){demo.setPointerCapture(e.pointerId);mv(e);demo.onpointermove=mv});
  demo.addEventListener('pointerup',function(){demo.onpointermove=null});
})();
