/* Loaded only by an explicitly approved production build with a real site token. */
(() => {
  'use strict';
  const token=document.currentScript?.dataset.token;
  if(location.protocol!=='https:' || location.hostname!=='www.abeltreefarm.com' ||
     !/^[a-f0-9]{32}$/i.test(token||'') || navigator.globalPrivacyControl===true ||
     navigator.doNotTrack==='1') return;
  const script=document.createElement('script');
  script.defer=true;
  script.src='https://static.cloudflareinsights.com/beacon.min.js';
  script.setAttribute('data-cf-beacon', JSON.stringify({token}));
  script.referrerPolicy='strict-origin-when-cross-origin';
  document.head.append(script);
})();
