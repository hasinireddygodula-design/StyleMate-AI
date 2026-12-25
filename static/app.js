const $ = (id) => document.getElementById(id);
let authMode = "login";
let profileDraft = {};

function show(screen) {
  ["authScreen","profileScreen","styleScreen","resultsScreen"].forEach(id => $(id).classList.add("hidden"));
  $(screen).classList.remove("hidden");
  $("logoutBtn").classList.toggle("hidden", screen === "authScreen");
  window.scrollTo({top:0, behavior:"smooth"});
}
function message(id, text) { $(id).textContent = text || ""; }
document.querySelectorAll(".tab").forEach(tab => tab.addEventListener("click", () => {
  authMode = tab.dataset.mode;
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t === tab));
  $("authTitle").textContent = authMode === "login" ? "Welcome back" : "Create your account";
  $("authSubtitle").textContent = authMode === "login" ? "Log in to continue your style journey." : "Sign up and start discovering your style.";
  $("authSubmit").innerHTML = (authMode === "login" ? "Log in" : "Create account") + " <span>→</span>";
  message("authMessage","");
}));
async function api(url, options={}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}
$("authForm").addEventListener("submit", async e => {
  e.preventDefault(); message("authMessage","");
  const payload = {email:$("email").value, password:$("password").value};
  try {
    await api("/api/"+authMode,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const profile = await api("/api/profile");
    if (profile) { renderResults(); } else { show("profileScreen"); }
  } catch(err) { message("authMessage",err.message); }
});
$("profileForm").addEventListener("submit", e => {
  e.preventDefault();
  const form = new FormData(e.target);
  profileDraft = Object.fromEntries(form.entries());
  if (!profileDraft.gender) { message("profileMessage","Please select a gender option."); return; }
  show("styleScreen");
});
$("backToProfile").addEventListener("click", () => show("profileScreen"));
$("styleForm").addEventListener("submit", async e => {
  e.preventDefault(); message("styleMessage","");
  const form = new FormData(e.target);
  const data = new FormData();
  Object.entries(profileDraft).forEach(([k,v]) => data.append(k,v));
  ["body_type","style","occasion","preferred_color"].forEach(k => data.append(k,form.get(k) || ""));
  const photo = $("photo").files[0]; if (photo) data.append("photo",photo);
  try {
    await api("/api/profile",{method:"POST",body:data});
    await renderResults();
  } catch(err) { message("styleMessage",err.message); }
});
async function renderResults() {
  const data = await api("/api/recommendations");
  $("resultTitle").textContent = `Looks picked for you, ${data.profile.name}.`;
  $("resultSubtitle").textContent = "A little inspiration, selected around your preferences.";
  $("profileChip").innerHTML = [data.profile.body_type,data.profile.style,data.profile.occasion].map(x=>`<span>✦ ${escapeHtml(x)}</span>`).join("");
  $("recommendationGrid").innerHTML = data.recommendations.map(item => `
    <article class="look-card">
      <img src="${item.image}" alt="${escapeHtml(item.title)}" loading="lazy" onerror="this.style.display='none'">
      <div class="look-content">
        <span class="tag">${escapeHtml(item.style)}</span><span class="tag">${escapeHtml(item.occasion)}</span>
        <h3>${escapeHtml(item.title)}</h3><p>${escapeHtml(item.description)}</p>       
<div class="look-actions">
    <a class="shop-link"
       href="https://www.myntra.com/search?q=${encodeURIComponent(item.search)}"
       target="_blank"
       rel="noopener">
       Shop similar ↗
    </a>

    <a class="search-link"
       href="https://www.google.com/search?tbm=isch&q=${encodeURIComponent(item.search)}"
       target="_blank"
       rel="noopener">
       More pictures ↗
    </a>
</div>
      </div>
    </article>`).join("");
  show("resultsScreen");
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
$("editStyle").addEventListener("click", async () => {
  const p = await api("/api/profile");
  if (p) {
    $("name").value=p.name; $("dob").value=p.dob; $("age").value=p.age;
    document.querySelectorAll('input[name="gender"]').forEach(x=>x.checked=x.value===p.gender);
    document.querySelectorAll('input[name="body_type"]').forEach(x=>x.checked=x.value===p.body_type);
    $("style").value=p.style; $("occasion").value=p.occasion; $("preferred_color").value=p.preferred_color;
  }
  show("styleScreen");
});
$("logoutBtn").addEventListener("click", async () => { await api("/api/logout",{method:"POST"}); show("authScreen"); });
(async function init(){
  try {
    const s=await api("/api/session");
    if(s.logged_in){const p=await api("/api/profile"); if(p) await renderResults(); else show("profileScreen");}
  } catch(e) {}
})();
