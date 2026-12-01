/* KOBLLUX ∆c — ponte do 🌱 Lado C (o gerado). */
(function(){
  const KEY="KOBLLUX_LADO_C_DELTA_C";
  let prev={}; try{prev=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(_){}
  const state={
    ...prev,
    version:"∆c.1",
    canonical_name:"🌱 Lado C (o gerado) → 19_KOBLLUX__Autor_Selos_Ano_Livro_Digital.md",
    role:"Fruto / Registro",
    law:"VERDADE × INTEGRAR ÷ Δ = ∞",
    cycle:[3,6,9,7],
    source_drive_id:"1bVWCE8gvAHyepoQb5UYz5X4ZaWZxyXJR",
    organs:["LIVRO_DIGITAL","SELOS","TIMELINE","CODEX_AZURE","WRITER","EXPORT","REGISTRO"],
    relation:"A↔B→C",
    last_seen:new Date().toISOString(),
    append_only:true
  };
  localStorage.setItem(KEY,JSON.stringify(state));
  window.KOBLLUX_LADO_C_DELTA_C=state;
})();