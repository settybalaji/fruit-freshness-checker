const $ = id => document.getElementById(id);

function add(parent, tag, text, cls = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = cls;
  parent.append(el);
  return el;
}

$("file").onchange = () => {
  const file = $("file").files[0];
  if (!file) return;
  $("preview").src = URL.createObjectURL(file);
  $("preview").hidden = false;
  $("scan").disabled = false;
  $("result").replaceChildren();
};

$("scan").onclick = async () => {
  const form = new FormData();
  form.append("image", $("file").files[0]);
  $("scan").disabled = true;
  $("result").textContent = "Checking...";
  try {
    const res = await fetch("/scan", { method: "POST", body: form });
    const d = await res.json();
    if (!res.ok) throw new Error(d.error);
    $("result").replaceChildren();
    const card = add($("result"), "div", "", d.fresh ? "card" : "card bad");
    add(card, "h2", `${d.fresh ? "Looks fresh" : "Looks rotten"}: ${d.fruit}`);
    const conf = d.confidence ? `${Math.round(d.confidence * 100)}% confidence, ` : "";
    add(card, "small", conf + d.mode);
    add(card, "p", d.tips, "tips");
    loadHistory();
  } catch (e) {
    $("result").textContent = e.message || "Scan failed. Check that the server is running.";
  }
  $("scan").disabled = false;
};

async function loadHistory() {
  const items = await (await fetch("/history")).json();
  $("history").replaceChildren();
  if (!items.length) add($("history"), "li", "Nothing yet. History needs the Java service running.");
  items.reverse().forEach(t => add($("history"), "li", t));
}
loadHistory();
