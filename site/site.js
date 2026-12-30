// Flip bumpers, step through line-ups, hide pictures whose host no longer serves them, and search design examples.
const root = document.documentElement;
const flip = document.querySelector(".flip");
function setAlliance(a) {
  root.dataset.alliance = a;
  if (flip) flip.textContent = a === "red" ? "Flip bumpers to blue" : "Flip bumpers to red";
  try { localStorage.setItem("alliance", a); } catch { /* private window */ }
}
setAlliance(root.dataset.alliance || "red");
flip?.addEventListener("click", () => setAlliance(root.dataset.alliance === "red" ? "blue" : "red"));

for (const img of document.querySelectorAll("img[data-hot]")) {
  const gone = () => { const f = img.closest("figure"); if (f && !f.classList.contains("keep")) f.classList.add("broken"); else img.remove(); };
  if (img.complete && !img.naturalWidth) gone(); else img.addEventListener("error", gone);
}

for (const row of document.querySelectorAll(".lane .lineup")) {
  const steps = row.previousElementSibling?.querySelector(".steps");
  if (!steps) continue;
  const [back, on] = steps.children;
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const show = () => { steps.hidden = row.scrollWidth <= row.clientWidth; back.disabled = row.scrollLeft < 8; on.disabled = row.scrollLeft > row.scrollWidth - row.clientWidth - 8; };
  const go = (d) => row.scrollBy({ left: d * row.clientWidth * .8, behavior: calm.matches ? "auto" : "smooth" });
  back.addEventListener("click", () => go(-1));
  on.addEventListener("click", () => go(1));
  row.addEventListener("scroll", show, { passive: true });
  addEventListener("resize", show);
  show();
}

// Only the public Pages site advertises the local installation.
const local = document.getElementById("local");
if (local && location.hostname === "ehartye.github.io") {
  const panel = document.getElementById("local-tools");
  if (panel?.showPopover) {
    panel.hidden = false;
    local.hidden = false;
    const openSample = () => {
      if (location.hash === "#local") {
        local.focus();
        panel.showPopover();
      }
    };
    openSample();
    addEventListener("hashchange", openSample);
  }
}

if (document.querySelector(".finder")) import("./finder.js");
