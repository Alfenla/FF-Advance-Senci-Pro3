let current = null;
const $ = id => document.getElementById(id);
async function api(url, opts={}) {
  const res = await fetch(url,{headers:{"Content-Type":"application/json"},...opts});
  const data = await res.json().catch(()=>({}));
  if(!res.ok) throw new Error(data.error || "Request failed");
  return data;
}
function renderSettings(settings) {
  const labels = {general:"General",red_dot:"Red Dot",scope_2x:"2X Scope",scope_4x:"4X Scope",sniper:"Sniper",free_look:"Free Look",fire_button:"Fire Button (%)",dpi:"Suggested DPI"};
  $("sliders").innerHTML = Object.entries(labels).map(([key,label]) => `<label class="slider-item"><span>${label} <b id="v-${key}">${settings[key] ?? 0}</b></span><input type="range" min="${key==='dpi'?200:0}" max="${key==='dpi'?800:200}" step="${key==='dpi'?20:1}" value="${settings[key] ?? 0}" data-key="${key}"></label>`).join("");
  $("sliders").querySelectorAll("input").forEach(el=>el.addEventListener("input",()=>{settings[el.dataset.key]=Number(el.value);$("v-"+el.dataset.key).textContent=el.value;}));
}
function renderGuns(guns) {
  $("guns").innerHTML = Object.entries(guns).map(([name,v])=>`<div class="gun-card"><b>${name}</b><span>Drag <strong>${v.drag}</strong></span><span>Scope <strong>${v.scope}</strong></span></div>`).join("");
}
$("generate")?.addEventListener("click", async()=>{
  try { current=await api("/api/generate",{method:"POST",body:JSON.stringify({device:$("device").value,ram:$("ram").value,style:$("style").value})});
    renderSettings(current.settings); renderGuns(current.guns); $("notice").textContent=current.notice; $("result").classList.remove("hidden");
  } catch(e){alert(e.message);}
});
$("save")?.addEventListener("click",async()=>{
  if(!current)return;
  const settings={...current.settings};
  $("sliders").querySelectorAll("input").forEach(el=>settings[el.dataset.key]=Number(el.value));
  try{await api("/api/profiles",{method:"POST",body:JSON.stringify({name:$("profile-name").value||"My Profile",device:current.device,ram:current.ram,style:current.style,settings})});location.reload();}catch(e){alert(e.message);}
});
$("export-txt")?.addEventListener("click",()=>{
  if(!current)return;
  const settings={...current.settings};$("sliders").querySelectorAll("input").forEach(el=>settings[el.dataset.key]=Number(el.value));
  const txt=`FF ADVANCE SENCI PRO\nDevice: ${current.device}\nStyle: ${current.style}\n\n`+Object.entries(settings).map(([k,v])=>`${k}: ${v}`).join("\n");
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([txt],{type:"text/plain"}));a.download="sensi-profile.txt";a.click();URL.revokeObjectURL(a.href);
});
window.loadProfile=async id=>{try{const p=await api("/api/profiles/"+id);current={device:p.device,settings:p.settings,style:"Saved"};renderSettings(p.settings);$("guns").innerHTML="<p class='muted'>Loaded saved profile. Generate a fresh profile to see weapon suggestions.</p>";$("result").classList.remove("hidden");$("profile-name").value=p.name;}catch(e){alert(e.message);}};
window.deleteProfile=async id=>{if(!confirm("Delete this profile?"))return;try{await api("/api/profiles/"+id,{method:"DELETE"});location.reload();}catch(e){alert(e.message);}};
$("order")?.addEventListener("click",async()=>{try{await api("/api/orders",{method:"POST",body:JSON.stringify({contact:$("contact").value,request:$("order-request").value,device:$("device").value})});$("order-msg").textContent="Request submitted."; $("contact").value="";$("order-request").value="";}catch(e){$("order-msg").textContent=e.message;}});
