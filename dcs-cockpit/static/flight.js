// heading and altitude readout, shared by both pages
function flight(d){const e=document.getElementById("f"),a=d.args,n=v=>v===undefined?"---":Math.round(v);
 const h=a.hdg===undefined?"---":String(Math.round(a.hdg)%360||360).padStart(3,"0");
 e.textContent=d.live?`HDG ${h}°M   ALT ${n(a.asl)} ft   AGL ${n(a.agl)} ft`:"HDG ---   ALT ---"}
