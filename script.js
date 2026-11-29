/* BhashaBiz frontend logic */
const API = window.API_URL ||
  (["localhost", "127.0.0.1"].includes(location.hostname) && location.port !== "8000" ? "http://127.0.0.1:8000" : "");
const $ = (id) => document.getElementById(id);
const micBtn = $("micButton") || $("mic");

let lang = localStorage.getItem("bb_lang") || "hi";
let busy = false;

const S = {
  hi: {
    hello: "Namaste! Aaj aapke business ka haal.",
    l1: "Aaj ki bikri", l2: "Kul baaki udhaar", l3: "Kam stock wale saamaan",
    h1: "Digital Khata", h2: "Stock", h3: "Haal ke len-den", h4: "WhatsApp reminders (simulated)",
    ph: "Yahan likhein ya mic dabakar bolein…", send: "Bhejein", other: "English",
    confirm: "Haan, karo", cancel: "Nahi", remind: "Reminder", reset: "Demo reset",
    listening: "Sun raha hoon…", conn: "Backend se connect nahi ho paya. Kya `uvicorn main:app --reload` chal raha hai?",
    nomic: "Is browser mein voice support nahi hai. Kripya type karein.", none: "Abhi kuch nahi.",
    cancelled: "Theek hai, cancel kar diya.", resetq: "Saara demo data reset karein?", resetok: "Demo data reset ho gaya.",
    types: { credit: "Udhaar", payment: "Payment", sale: "Cash sale", reminder: "Reminder" },
    ex: ["Ramesh ko do kilo chawal udhaar diya, ek sau chaalis rupaye", "Ramesh ka kitna udhaar baaki hai?",
         "Chawal ka stock kitna bacha hai?", "Ramesh ko payment reminder bhejo", "Suresh ne sau rupaye diye"],
  },
  en: {
    hello: "Hello! Here is how your business is doing today.",
    l1: "Today's sales", l2: "Total outstanding credit", l3: "Low-stock items",
    h1: "Digital Khata", h2: "Inventory", h3: "Recent transactions", h4: "WhatsApp reminders (simulated)",
    ph: "Type here or press the mic and speak…", send: "Send", other: "हिंदी",
    confirm: "Yes, do it", cancel: "No", remind: "Remind", reset: "Reset demo",
    listening: "Listening…", conn: "Cannot reach the backend. Is `uvicorn main:app --reload` running?",
    nomic: "Voice input isn't supported in this browser. Please type instead.", none: "Nothing yet.",
    cancelled: "Okay, cancelled.", resetq: "Reset all demo data?", resetok: "Demo data reset.",
    types: { credit: "Credit", payment: "Payment", sale: "Cash sale", reminder: "Reminder" },
    ex: ["Ramesh ko do kilo chawal udhaar diya, ek sau chaalis rupaye", "Ramesh ka kitna udhaar baaki hai?",
         "Chawal ka stock kitna bacha hai?", "Ramesh ko payment reminder bhejo", "Suresh ne sau rupaye diye"],
  },
};
const T = (k) => S[lang][k];
const inr = (n) => "₹" + Math.round(Number(n) || 0).toLocaleString("en-IN");

function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") e.className = v;
    else if (k.startsWith("data-")) e.setAttribute(k, v);
    else e[k] = v;
  }
  kids.forEach((c) => e.append(c));
  return e;
}

async function api(path, opts) {
  let r;
  try { r = await fetch(API + path, opts); } catch { throw new Error(T("conn")); }
  let j = null;
  try { j = await r.json(); } catch { /* not JSON */ }
  if (!r.ok) throw new Error(j && j.detail ? String(j.detail) : "HTTP " + r.status);
  return j;
}
const post = (path, body) =>
  api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

function applyLang() {
  document.documentElement.lang = lang === "hi" ? "hi" : "en";
  ["hello", "l1", "l2", "l3", "h1", "h2", "h3", "h4"].forEach((id) => ($(id).textContent = T(id)));
  $("txt").placeholder = T("ph");
  $("send").textContent = T("send");
  $("lang").textContent = T("other");
  $("reset").textContent = T("reset");
  const ex = $("ex");
  ex.replaceChildren(...T("ex").map((t) => el("button", { class: "alt sm", textContent: t, "data-cmd": t })));
}

function emptyRow(msg) { return el("tr", {}, el("td", { textContent: msg })); }

function render(d) {
  $("sales").textContent = inr(d.today_sales);
  $("due").textContent = inr(d.outstanding);
  $("lowc").textContent = d.products.filter((p) => p.qty <= p.min_stock).length;

  const k = $("khata"); k.replaceChildren();
  if (!d.customers.length) k.append(emptyRow(T("none")));
  d.customers.forEach((c) => {
    k.append(el("tr", {},
      el("td", { textContent: c.name }),
      el("td", { class: c.balance > 0 ? "neg" : "ok", textContent: inr(c.balance) }),
      el("td", {}, c.balance > 0
        ? el("button", { class: "alt sm", textContent: T("remind"), "data-cmd": `${c.name} ko payment reminder bhejo` })
        : "")));
  });

  const s = $("stock"); s.replaceChildren();
  d.products.forEach((p) => {
    s.append(el("tr", {},
      el("td", { textContent: p.name }),
      el("td", { class: p.qty <= p.min_stock ? "low" : "", textContent: `${+p.qty.toFixed(2)} ${p.unit}` }),
      el("td", { textContent: inr(p.price) })));
  });

  const r = $("recent"); r.replaceChildren();
  if (!d.transactions.length) r.append(el("div", { class: "sub", textContent: T("none") }));
  d.transactions.slice(0, 8).forEach((t) => {
    const what = [t.customer, t.product && t.qty ? `${t.product} ${t.qty}` : t.product].filter(Boolean).join(" · ");
    r.append(el("div", { class: "row", style: "justify-content:space-between;border-bottom:1px solid #eee;padding:6px 0" },
      el("span", { textContent: `${T("types")[t.type] || t.type}: ${what}` }),
      el("b", { textContent: inr(t.amount) })));
  });

  const w = $("wa"); w.replaceChildren();
  if (!d.messages.length) w.append(el("div", { class: "sub", textContent: T("none") }));
  d.messages.forEach((m) => {
    w.append(el("div", { class: "wa" }, el("b", { textContent: m.customer + ": " }), m.body,
      el("div", { class: "sub", textContent: m.status })));
  });
}

async function refresh() {
  try { render(await api("/api/summary")); }
  catch (e) {
    showReply(e.message, true);
    ["khata", "stock"].forEach((id) => $(id).replaceChildren(emptyRow("—")));
  }
}

function showReply(msg, isErr = false, parsed = null, pendingId = null) {
  const box = $("reply"); box.replaceChildren();
  const m = el("div", { class: "msg" + (isErr ? " err" : "") }, msg);
  if (parsed && (parsed.customer || parsed.product || parsed.amount)) {
    const bits = [parsed.customer, parsed.product && `${parsed.product}${parsed.quantity ? " " + parsed.quantity + " " + (parsed.unit || "") : ""}`,
      parsed.amount && inr(parsed.amount)].filter(Boolean).join(" · ");
    m.append(el("div", { class: "sub", textContent: bits }));
  }
  if (pendingId) {
    m.append(el("div", { class: "row", style: "margin-top:8px" },
      el("button", { textContent: T("confirm"), onclick: () => doConfirm(pendingId) }),
      el("button", { class: "alt", textContent: T("cancel"), onclick: () => showReply(T("cancelled")) })));
  }
  box.append(m);
}

async function send(text) {
  text = (text || "").trim();
  if (!text || busy) return;
  busy = true; $("txt").value = text;
  try {
    const r = await post("/api/voice/process", { text, lang });
    showReply(r.message, false, r.parsed, r.status === "confirm" ? r.pending_id : null);
    if (r.status !== "confirm") $("txt").value = "";
  } catch (e) { showReply(e.message, true); }
  busy = false;
}

async function doConfirm(id) {
  if (busy) return;
  busy = true;
  try {
    const r = await post("/api/voice/confirm", { id, lang });
    showReply(r.message);
    $("txt").value = "";
    await refresh();
  } catch (e) { showReply(e.message, true); }
  busy = false;
}

const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let rec = null, tick = null, t0 = 0;

function stopTimer() { clearInterval(tick); $("timer").textContent = ""; micBtn.classList.remove("rec", "recording"); }

micBtn.addEventListener("click", () => {
  if (!SR) return showReply(T("nomic"), true);
  if (rec) { rec.stop(); return; }
  rec = new SR();
  rec.lang = "en-IN";
  rec.interimResults = true;
  let heard = "";
  rec.onresult = (e) => { heard = [...e.results].map((r) => r[0].transcript).join(" "); $("txt").value = heard; };
  rec.onerror = (e) => showReply("Mic error: " + e.error, true);
  rec.onend = () => { stopTimer(); rec = null; if (heard.trim()) send(heard); };
  t0 = Date.now();
  tick = setInterval(() => { $("timer").textContent = T("listening") + " " + Math.floor((Date.now() - t0) / 1000) + "s"; }, 250);
  micBtn.classList.add("rec", "recording");
  rec.start();
});

$("send").addEventListener("click", () => send($("txt").value));
$("txt").addEventListener("keydown", (e) => { if (e.key === "Enter") send($("txt").value); });
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-cmd]");
  if (b) send(b.getAttribute("data-cmd"));
});
$("lang").addEventListener("click", () => {
  lang = lang === "hi" ? "en" : "hi";
  localStorage.setItem("bb_lang", lang);
  applyLang(); refresh();
});
$("reset").addEventListener("click", async () => {
  if (!confirm(T("resetq"))) return;
  try { await post("/api/reset", {}); showReply(T("resetok")); await refresh(); }
  catch (e) { showReply(e.message, true); }
});

applyLang();
refresh();
