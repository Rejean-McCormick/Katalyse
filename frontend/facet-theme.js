/* Appearance only. No login state, business state, external requests or token storage. */
(function(){
  'use strict';
  const key='katalyse.facet.appearance';
  const media=window.matchMedia('(prefers-color-scheme: dark)');
  let preference='system';
  try { const saved=localStorage.getItem(key); if(['system','light','dark'].includes(saved))preference=saved; } catch (_) {}
  function apply(){document.documentElement.dataset.koaTheme=preference==='system'?(media.matches?'dark':'light'):preference;}
  apply();
  const onSystem=()=>{if(preference==='system')apply();};
  if(media.addEventListener)media.addEventListener('change',onSystem);else if(media.addListener)media.addListener(onSystem);
  document.addEventListener('DOMContentLoaded',()=>{
    const select=document.getElementById('facet-theme');
    if(!select)return;
    select.value=preference;
    select.addEventListener('change',()=>{
      if(!['system','light','dark'].includes(select.value))return;
      preference=select.value;apply();
      try{localStorage.setItem(key,preference);}catch(_){}
    });
  },{once:true});
})();
