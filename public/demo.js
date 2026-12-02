(function(){
  function init(demo){
    var imgs=demo.querySelectorAll('img'),b=imgs[1],bar=demo.querySelector('.bar,#bar');
    function set(f){f=Math.max(0,Math.min(1,f));b.style.clipPath='inset(0 0 0 '+(f*100)+'%)';bar.style.left=(f*100)+'%'}
    set(0.5);
    demo.addEventListener('dragstart',function(e){e.preventDefault()});
    demo.addEventListener('selectstart',function(e){e.preventDefault()});
    function mv(e){var r=demo.getBoundingClientRect();set((e.clientX-r.left)/r.width)}
    demo.addEventListener('pointerdown',function(e){e.preventDefault();demo.setPointerCapture(e.pointerId);mv(e);demo.onpointermove=mv});
    demo.addEventListener('pointerup',function(){demo.onpointermove=null});
  }
  Array.prototype.forEach.call(document.querySelectorAll('#demo,.demo'),init);
})();
