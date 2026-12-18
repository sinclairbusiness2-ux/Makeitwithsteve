(function(){
var B=document.body,WA=B.dataset.wa||'',$=function(i){return document.getElementById(i)};
var lk=$('lk');if(lk)lk.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){lk.classList.remove('open')})});
addEventListener('scroll',function(){var h=document.querySelector('header');if(h)h.style.boxShadow=scrollY>10?'0 8px 24px rgba(0,0,0,.4)':'none'},{passive:true});
var items=document.querySelectorAll('.rv');
if('IntersectionObserver' in window){var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');o.unobserve(x.target)}})},{threshold:.1});items.forEach(function(e){o.observe(e)})}else{items.forEach(function(e){e.classList.add('in')})}
function openWA(m){var u='https://wa.me/'+WA+'?text='+encodeURIComponent(m);var w=window.open(u,'_blank');if(!w)location.href=u}
var cf=$('cf');if(cf)cf.addEventListener('submit',function(e){e.preventDefault();var f=e.target;openWA('Hello Steve, my name is '+f.n.value+'.\nI am interested in: '+f.s.value+'\n\n'+f.m.value+(f.e.value?'\n\nEmail: '+f.e.value:''))});
var sc=$('sc');if(sc)sc.onclick=function(){var u=location.href.split('#')[0];try{navigator.clipboard.writeText(u).then(function(){sc.textContent='Copied ✓'})}catch(_){prompt('Copy this link',u)}};
var f=$('sf');if(f){var st=[].slice.call(f.querySelectorAll('.st')),E=$('err'),n=0;
function go(i){n=i;st.forEach(function(e,k){e.classList.toggle('on',k===i)});$('pb').style.width=((i+1)/st.length*100)+'%';$('sn').textContent='Step '+(i+1)+' of '+st.length;$('bk').style.visibility=i?'visible':'hidden';$('nx').style.display=i<st.length-1?'':'none';$('sd').style.display=i<st.length-1?'none':'';E.textContent='';scrollTo(0,0)}
function ok(){var s=st[n],x,i,o;var r=s.querySelectorAll('input[required],textarea[required]');for(i=0;i<r.length;i++){x=r[i];if(!x.value.trim()){x.focus();E.textContent='Please fill in the required fields marked *.';return false}}
var q=s.querySelectorAll('.opts[data-req]');for(i=0;i<q.length;i++){if(!q[i].querySelector('input:checked')){E.textContent='Please choose an option for each question marked *.';return false}}return true}
$('nx').onclick=function(){if(ok())go(n+1)};$('bk').onclick=function(){go(n-1)};
f.addEventListener('submit',function(e){e.preventDefault();if(n<st.length-1){if(ok())go(n+1);return}if(!ok())return;
var d=new FormData(f),g=function(k){return(d.get(k)||'').toString().trim()},L=function(a,b){return b?a+': '+b+'\n':''};
openWA('Hello Steve, I would like to start a website project.\n\nBUSINESS\n'+L('Name',g('bn'))+L('Slogan',g('sl'))+L('What we do',g('bd'))+L('Products/services',g('ps'))+L('Location',g('lo'))+L('Shop or office',g('sh'))+L('Hours',g('hr'))+'\nCONTACT\n'+L('WhatsApp',g('wa'))+L('Phone',g('ph'))+L('Email',g('em'))+L('Social media',g('so'))+'\nWEBSITE\n'+L('Main goal',g('go'))+L('Pages',d.getAll('pg').join(', '))+'\nDOMAIN, TIMING, BUDGET\n'+L('Domain/hosting',g('dm'))+L('Deadline',g('dl'))+L('Budget',g('bu'))+L('Logo and photos',g('lg')))})}
})();
