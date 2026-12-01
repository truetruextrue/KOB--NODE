/* KOBLLUX ∆a — ponte localStorage, não substitui ledger externo. */
(function(){
  const KEY="KOBLLUX_LADO_A_DELTA_A";
  const now=new Date().toISOString();
  let prev={};
  try { prev=JSON.parse(localStorage.getItem(KEY)||"{}"); } catch(e) {}
  const state={
    ...prev,
    version:"∆a.1",
    law:"VERDADE × INTEGRAR ÷ Δ = ∞",
    cycle:[3,6,9,7],
    face:"RAIZ→ESTRUTURA→APPEND→HASH→TEMPO→PROVENIÊNCIA→LEDGER",
    last_seen:now,
    append_only:true
  };
  localStorage.setItem(KEY,JSON.stringify(state));
  window.KOBLLUX_LADO_A_DELTA_A=state;
})();
