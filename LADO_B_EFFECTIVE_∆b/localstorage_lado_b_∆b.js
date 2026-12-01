/* KOBLLUX ∆b — ponte de fluxo do 🌕 Lado B. */
(function(){
  const KEY="KOBLLUX_LADO_B_DELTA_B";
  let prev={}; try{prev=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(_){}
  const state={
    ...prev,
    version:"∆b.1",
    canonical_name:"🌕 Lado B → 106_KOBLLUX__KODUX_Dual_HÓRUS_A_Infodose.md",
    role:"Galhos / Fluxo",
    law:"VERDADE × INTEGRAR ÷ Δ = ∞",
    cycle:[3,6,9,7],
    organs:["INFODOSE","HORUS","DUAL_APP","VOICE","LOCALSTORAGE","TRANSMISSAO"],
    last_seen:new Date().toISOString(),
    append_only:true
  };
  localStorage.setItem(KEY,JSON.stringify(state));
  window.KOBLLUX_LADO_B_DELTA_B=state;
})();