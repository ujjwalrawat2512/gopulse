package main

import "net/http"

const dashboardHTML = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GoPulse Dashboard</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial;background:#09111f;color:#ecf2ff}header{display:flex;justify-content:space-between;padding:20px 32px;border-bottom:1px solid #26364f}h1,h2{margin:0}main{max-width:1100px;margin:auto;padding:24px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:20px}.card{background:#111d31;border:1px solid #26364f;border-radius:12px;padding:18px}.number{font-size:30px;font-weight:700}.label{color:#9dafcc}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:10px;border-bottom:1px solid #26364f}.badge{border-radius:999px;padding:4px 9px;font-weight:700}.UP{background:#173e36;color:#43d9a3}.DOWN{background:#4a2028;color:#ff6b7a}.ERROR{color:#ff6b7a}.WARN{color:#ffd166}.INFO{color:#73b7ff}@media(max-width:760px){.cards{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}
</style></head><body><header><h1>GoPulse</h1><span id="engine">Checking...</span></header><main>
<div class="cards"><div class="card"><div class="number" id="total">0</div><div class="label">Total logs</div></div><div class="card"><div class="number" id="errors">0</div><div class="label">Errors</div></div><div class="card"><div class="number" id="warnings">0</div><div class="label">Warnings</div></div><div class="card"><div class="number" id="services">0</div><div class="label">Monitored services</div></div></div>
<div class="grid"><section class="card"><h2>Service Health</h2><table><thead><tr><th>Service</th><th>Status</th></tr></thead><tbody id="health"></tbody></table></section><section class="card"><h2>Recent Logs</h2><table><thead><tr><th>Level</th><th>Service</th><th>Message</th></tr></thead><tbody id="logs"></tbody></table></section></div></main>
<script>
const escapeHTML=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'})[c]);
async function refresh(){const [stats,health,logs]=await Promise.all([fetch('/api/stats').then(r=>r.json()),fetch('/api/health').then(r=>r.json()),fetch('/api/logs').then(r=>r.json())]);document.querySelector('#total').textContent=stats.total_logs_ingested;document.querySelector('#errors').textContent=stats.error_count;document.querySelector('#warnings').textContent=stats.warning_count;document.querySelector('#services').textContent=stats.services_monitored;document.querySelector('#engine').textContent=stats.engine_status;document.querySelector('#health').innerHTML=Object.values(health).map(s=>'<tr><td>'+escapeHTML(s.service_name)+'</td><td><span class="badge '+escapeHTML(s.status)+'">'+escapeHTML(s.status)+'</span></td></tr>').join('')||'<tr><td colspan="2">No probes configured</td></tr>';document.querySelector('#logs').innerHTML=logs.slice(0,20).map(l=>'<tr><td class="'+escapeHTML(l.level)+'">'+escapeHTML(l.level)+'</td><td>'+escapeHTML(l.service)+'</td><td>'+escapeHTML(l.message)+'</td></tr>').join('')||'<tr><td colspan="3">No logs yet</td></tr>'}refresh();setInterval(refresh,3000);
</script></body></html>`

func (app *App) dashboard(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path != "/" {
		http.NotFound(w, r)
		return
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	_, _ = w.Write([]byte(dashboardHTML))
}
