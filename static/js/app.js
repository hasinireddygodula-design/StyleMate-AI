const $ = s => document.querySelector(s);
$('#dob')?.addEventListener('change', e => {
  const b = new Date(e.target.value), t = new Date();
  let a = t.getFullYear() - b.getFullYear();
  if (t.getMonth() < b.getMonth() || (t.getMonth() === b.getMonth() && t.getDate() < b.getDate())) a--;
  $('#age').value = a >= 0 ? a : '';
});
$('#photo')?.addEventListener('change', e => {
  const f = e.target.files[0]; if (!f) return;
  if (f.size > 5 * 1024 * 1024) { alert('Photo must be under 5 MB.'); e.target.value = ''; return; }
  const p = $('#preview'); p.src = URL.createObjectURL(f); p.hidden = false;
});
document.querySelectorAll('.fav').forEach(btn => btn.onclick = async () => {
  try {
    const r = await fetch('/favourite/' + btn.dataset.id, {method: 'POST', body: new URLSearchParams({csrf: btn.dataset.csrf})});
    const d = await r.json(); btn.textContent = d.saved ? 'Saved ♥' : 'Save ♡';
  } catch { alert('Could not save. Refresh the page and log in again.'); }
});
