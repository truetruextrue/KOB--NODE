/* KOBLLUX · 3 CAMADAS + 3 PONTES · checkpoint cliente */
(function(){
  const K={
    A:"KOBLLUX_LADO_A_DELTA_A",
    B:"KOBLLUX_LADO_B_DELTA_B",
    C:"KOBLLUX_LADO_C_DELTA_C",
    ABC:"KOBLLUX_TRIADE_ABC_WHATLOOP"
  };
  const parse=k=>{try{return JSON.parse(localStorage.getItem(k)||"null")}catch(_){return null}};
  const state={
    version:"∆abc.1",
    ts:new Date().toISOString(),
    relation:"A↔B→C→A'",
    A:parse(K.A),
    B:parse(K.B),
    C:parse(K.C),
    bridges:{
      PONTE_01:{from:"GitHub",to:"Drive",status:"external-verified"},
      PONTE_02:{from:"Drive",to:"LocalStorage",status:"client-active"},
      PONTE_03:{from:"LocalStorage",to:"MYRMIDE",status:"checkpoint-emitted"}
    },
    manifest_payload_sha256:"dd11a3eb4864dcf2114e65a99db834d1f8bb6fb5a6ffcafea8600343c5332d76",
    append_only:true
  };
  localStorage.setItem(K.ABC,JSON.stringify(state));
  window.KOBLLUX_TRIADE_ABC_WHATLOOP=state;
  window.dispatchEvent(new CustomEvent("kobllux:whatloop:checkpoint",{detail:state}));
})();