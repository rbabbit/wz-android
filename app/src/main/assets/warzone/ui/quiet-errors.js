/* Technical diagnostics are log-only, including engine startup failures. */
(() => {
  'use strict';
  if(window.WarzoneErrorPresentation)return;
  const records=[];
  function record(stage,error){
    const detail=String(error?.stack||error?.message||error||'');
    records.push({stage,detail,time:Date.now()});if(records.length>40)records.shift();
    console.error('[Warzone '+stage+']',detail);
  }
  window.WarzoneErrorPresentation={record,report:()=>records.slice()};
  // Native fatal-error dialogs use alert in the engine page. Keep the log;
  // do not claim engine readiness, retry, resume or alter the failure path.
  window.alert=message=>record('engine alert',message);
  const style=document.createElement('style');
  style.textContent='#loading-error,#loading-error-message,#runtimeErrToastContainer,#runtimeErrToast,#displayErrorLogs,#unsupported-browser{display:none!important}';
  document.head.appendChild(style);
})();
