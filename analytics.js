/* Consent banner + outbound supplier click tracking for every page except the homepage (which has its own). */
(function(){
  function stored(){try{return localStorage.getItem('cookieConsent');}catch(e){return null;}}
  function ev(name,p){if(typeof gtag==='function')gtag('event',name,p||{});}

  function hide(b){if(b&&b.parentNode)b.parentNode.removeChild(b);}
  function banner(){
    if(stored()||document.getElementById('consent-banner'))return;
    var b=document.createElement('div');
    b.id='consent-banner';
    b.setAttribute('style','position:fixed;bottom:0;left:0;right:0;background:var(--bg2,#111);border-top:0.5px solid var(--border2,#333);padding:1rem 1.5rem calc(1rem + env(safe-area-inset-bottom,0));z-index:1000;backdrop-filter:blur(12px);');
    b.innerHTML='<div style="max-width:900px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;">'+
      '<div style="flex:1;min-width:240px;"><div style="font-size:14px;font-weight:700;color:var(--text,#fff);margin-bottom:3px;">Help us build better guides 🧬</div>'+
      '<div style="font-size:12.5px;color:var(--text3,#999);line-height:1.5;">We track which guides and suppliers people use. No personal data, no ads, never sold. <a href="/privacy.html" style="color:var(--green,#3ddc84);text-decoration:none;">Privacy policy</a></div></div>'+
      '<div style="display:flex;align-items:center;gap:12px;flex-shrink:0;">'+
      '<button type="button" data-c="denied" style="background:transparent;color:var(--text3,#999);border:none;padding:6px 10px;font-size:12px;cursor:pointer;text-decoration:underline;">No thanks</button>'+
      '<button type="button" data-c="granted" style="background:var(--green,#3ddc84);color:#0a0a0f;border:none;padding:10px 24px;border-radius:100px;font-size:13px;font-weight:800;cursor:pointer;">Yes, help out →</button></div></div>';
    b.addEventListener('click',function(e){
      var c=e.target.getAttribute&&e.target.getAttribute('data-c');if(!c)return;
      try{localStorage.setItem('cookieConsent',c);}catch(x){}
      if(c==='granted'&&typeof gtag==='function'){gtag('consent','update',{analytics_storage:'granted'});ev('Accepted Cookies',{choice:'accept'});}
      hide(b);
    });
    document.body.appendChild(b);
  }

  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
    var u;try{u=new URL(a.href,location.href);}catch(x){return;}
    if(!/^https?:$/.test(u.protocol)||/(^|\.)thepeptideradar\.com$/.test(u.hostname)||u.hostname===location.hostname)return;
    var m=(a.textContent||'').match(/Visit\s+(.+?)\s*→/);
    var name=a.getAttribute('data-supplier')||(m?m[1]:'');
    if(name)ev('Clicked Supplier - Visit Site',{supplier_name:name,supplier_url:u.origin+u.pathname,page_path:location.pathname,transport_type:'beacon'});
    else ev('Outbound Click',{link_domain:u.hostname,page_path:location.pathname,transport_type:'beacon'});
  },true);

  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',banner);else banner();
})();
