// This isolated copy of the workspace reads only the included fictional sample.
const finishes = new Set(["original", "graphite", "juniper", "folio"]);
function applyFinish(name) {
  const root=document.documentElement;
  root.dataset.switching="";
  root.dataset.finish = finishes.has(name) ? name : "original";
  requestAnimationFrame(()=>requestAnimationFrame(()=>delete root.dataset.switching));
}
applyFinish(location.hash.slice(1));
addEventListener("message", event => {
  if (event.origin === location.origin && event.source === parent) applyFinish(event.data?.finish);
});
window.fetch = async (input, options = {}) => {
  const url = new URL(input instanceof Request ? input.url : input, location.href);
  const method = options.method || (input instanceof Request ? input.method : "GET");
  if (method !== "GET") return Response.json({detail:"This appearance sample supports browsing. Changes belong in the local workspace."}, {status:405});
  const key = url.pathname;
  if (Object.hasOwn(appearanceSample, key)) return Response.json(appearanceSample[key]);
  if (key.endsWith("/local-evaluations")) return Response.json([]);
  return Response.json({detail:"This view is outside the captured appearance sample."}, {status:404});
};
document.addEventListener("click", event => {
  const link = event.target.closest("a[href]");
  if (!link || link.hash && link.pathname === location.pathname) return;
  event.preventDefault();
  const note = document.getElementById("sample-message") || document.createElement("div");
  note.id = "sample-message"; note.setAttribute("role","status");
  note.textContent = "External links and file downloads are outside this appearance sample.";
  document.body.append(note);
  clearTimeout(note.hideTimer);
  note.hideTimer = setTimeout(() => note.remove(), 3200);
});
// Scroll only paints a reading indicator. Browser wheel/touch behavior stays native.
const meter=document.createElement("div");
meter.id="reading-progress";meter.setAttribute("aria-hidden","true");document.body.append(meter);
function paintProgress() {
  const room=document.documentElement.scrollHeight-innerHeight;
  meter.style.transform="scaleX("+(room>0 ? Math.min(1,Math.max(0,scrollY/room)) : 0)+")";
}
addEventListener("scroll",paintProgress,{passive:true});addEventListener("resize",paintProgress);
new ResizeObserver(paintProgress).observe(document.body);
