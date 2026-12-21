(function(){var a=document.getElementById('age');
try{if(!localStorage.getItem('age18'))a.classList.add('on')}catch(e){a.classList.add('on')}
document.getElementById('yes').onclick=function(){try{localStorage.setItem('age18','1')}catch(e){}a.classList.remove('on')};
document.addEventListener('click',function(e){var t=e.target.closest('[data-track]');if(t&&window.gtag)gtag('event',t.dataset.track==='call'?'call_click':'whatsapp_click',{link_url:t.href,page_path:location.pathname})});
var b=document.getElementById('sbtn'),s=document.getElementById('sbox'),q=document.getElementById('q'),r=document.getElementById('res'),d=null;
b.onclick=function(){s.hidden=!s.hidden;if(!s.hidden){q.focus();if(!d)fetch('search.json').then(function(x){return x.json()}).then(function(j){d=j})}};
q.oninput=function(){var v=q.value.toLowerCase().trim();r.innerHTML='';if(!v||!d)return;
d.filter(function(i){return i.n.toLowerCase().indexOf(v)>-1}).slice(0,8).forEach(function(i){var l=document.createElement('a');l.href=i.u;l.textContent=i.n;var p=document.createElement('span');p.textContent=i.p+' AED';l.appendChild(p);r.appendChild(l)})};
})();
