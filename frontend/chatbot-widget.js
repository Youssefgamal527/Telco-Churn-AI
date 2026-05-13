
(function () {
  "use strict";

  const API = window.location.origin;
  let history = [];
  let isOpen = false;
  let isBusy = false;
  let customerCtx = null;
  let recognition = null;
  let isListening = false;
  let unreadCount = 0;

  const FAQS = [
    "ما هي باقات الإنترنت المتاحة؟",
    "كيف أدفع فاتورتي؟",
    "عندي مشكلة في الاتصال",
    "ما هي عروض الولاء؟",
    "What internet plans do you offer?",
    "How can I upgrade my plan?",
  ];

  // ── CSS ─────────────────────────────────────────────────────
  const CSS = `
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=DM+Sans:wght@300;400;500&display=swap');
  #tw{all:initial;font-family:'DM Sans',sans-serif;}
  #tw *{box-sizing:border-box;margin:0;padding:0;font-family:inherit;}

  /* ── FAB ── */
  #tw-fab{
    position:fixed;bottom:26px;right:26px;z-index:9999;
    width:58px;height:58px;border-radius:50%;border:none;cursor:pointer;
    background:linear-gradient(135deg,#0ea5e9,#6366f1);
    display:flex;align-items:center;justify-content:center;
    box-shadow:0 4px 20px rgba(14,165,233,.5);
    transition:transform .2s,box-shadow .2s;
    animation:tw-pulse 3s infinite;
  }
  #tw-fab:hover{transform:scale(1.1);box-shadow:0 6px 28px rgba(14,165,233,.7);animation:none;}
  @keyframes tw-pulse{0%,100%{box-shadow:0 4px 20px rgba(14,165,233,.5),0 0 0 0 rgba(14,165,233,.25);}60%{box-shadow:0 4px 20px rgba(14,165,233,.5),0 0 0 12px rgba(14,165,233,0);}}
  #tw-fab .ic{position:absolute;transition:opacity .2s,transform .25s;}
  #tw-fab .ic-chat{opacity:1;transform:scale(1);}
  #tw-fab .ic-x{opacity:0;transform:scale(.4) rotate(90deg);}
  #tw-fab.open .ic-chat{opacity:0;transform:scale(.4) rotate(-90deg);}
  #tw-fab.open .ic-x{opacity:1;transform:scale(1) rotate(0);}

  #tw-badge{
    position:absolute;top:-3px;right:-3px;
    width:20px;height:20px;border-radius:50%;
    background:#ef4444;color:#fff;font-size:10px;font-weight:700;
    display:none;align-items:center;justify-content:center;
    border:2px solid #0f172a;
  }

  /* ── WINDOW ── */
  #tw-win{
    position:fixed;bottom:96px;right:26px;z-index:9998;
    width:390px;height:600px;border-radius:22px;overflow:hidden;
    background:#0c1524;border:1px solid #1e3048;
    box-shadow:0 24px 60px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.04);
    display:flex;flex-direction:column;
    transform:scale(.86) translateY(24px);opacity:0;pointer-events:none;
    transform-origin:bottom right;
    transition:transform .28s cubic-bezier(.34,1.56,.64,1),opacity .2s ease;
  }
  #tw-win.open{transform:scale(1) translateY(0);opacity:1;pointer-events:all;}

  /* ── HEADER ── */
  #tw-header{
    flex-shrink:0;padding:14px 16px;
    background:linear-gradient(135deg,#0a1628 0%,#0f1e38 100%);
    border-bottom:1px solid #1a2d47;
    display:flex;align-items:center;gap:10px;
  }
  #tw-av{
    width:40px;height:40px;border-radius:50%;flex-shrink:0;
    background:linear-gradient(135deg,#0ea5e9,#6366f1);
    display:flex;align-items:center;justify-content:center;font-size:18px;
    position:relative;
  }
  #tw-av::after{
    content:'';position:absolute;bottom:1px;right:1px;
    width:10px;height:10px;background:#22c55e;border-radius:50%;border:2px solid #0a1628;
  }
  #tw-info h3{font-family:'Syne',sans-serif;font-size:14px;font-weight:700;color:#e2e8f0;letter-spacing:.02em;}
  #tw-info p{font-size:11px;color:#22c55e;margin-top:1px;}
  #tw-hbtns{margin-left:auto;display:flex;gap:6px;}
  .tw-hbtn{
    background:none;border:1px solid #1e3048;color:#64748b;
    font-size:10px;padding:4px 8px;border-radius:6px;cursor:pointer;
    transition:all .2s;white-space:nowrap;
  }
  .tw-hbtn:hover{border-color:#0ea5e9;color:#0ea5e9;}

  /* ── CUSTOMER LOOKUP BAR ── */
  #tw-lookup{
    flex-shrink:0;padding:8px 12px;
    background:#08111e;border-bottom:1px solid #1a2d47;
    display:flex;gap:6px;align-items:center;
  }
  #tw-lookup input{
    flex:1;background:#111c2e;border:1px solid #1e3048;border-radius:8px;
    padding:6px 10px;color:#e2e8f0;font-size:12px;outline:none;
    transition:border-color .2s;
  }
  #tw-lookup input:focus{border-color:#0ea5e9;}
  #tw-lookup input::placeholder{color:#374151;}
  #tw-lookup button{
    background:linear-gradient(135deg,#0ea5e9,#6366f1);border:none;
    border-radius:8px;padding:6px 10px;color:#fff;font-size:11px;
    font-weight:600;cursor:pointer;white-space:nowrap;transition:opacity .2s;
  }
  #tw-lookup button:hover{opacity:.85;}
  #tw-customer-tag{
    display:none;align-items:center;gap:6px;
    padding:4px 8px 4px 12px;background:#08111e;border-bottom:1px solid #1a2d47;
    flex-shrink:0;
  }
  #tw-customer-tag span{font-size:11px;color:#94a3b8;flex:1;}
  #tw-customer-tag .risk-pill{
    font-size:10px;font-weight:600;padding:2px 8px;border-radius:12px;
  }
  .risk-loyal{background:rgba(34,197,94,.15);color:#22c55e;}
  .risk-atrisk{background:rgba(251,191,36,.15);color:#fbbf24;}
  .risk-high{background:rgba(239,68,68,.15);color:#ef4444;}
  #tw-customer-tag button{background:none;border:none;color:#475569;cursor:pointer;font-size:14px;padding:0 4px;}

  /* ── MESSAGES ── */
  #tw-msgs{
    flex:1;overflow-y:auto;padding:14px;
    display:flex;flex-direction:column;gap:10px;scroll-behavior:smooth;
  }
  #tw-msgs::-webkit-scrollbar{width:4px;}
  #tw-msgs::-webkit-scrollbar-track{background:transparent;}
  #tw-msgs::-webkit-scrollbar-thumb{background:#1e3048;border-radius:2px;}

  /* ── FAQ CHIPS ── */
  #tw-faqs{display:flex;flex-wrap:wrap;gap:5px;padding-bottom:2px;}
  .tw-chip{
    background:#0f1e38;border:1px solid #1e3048;color:#94a3b8;
    font-size:11.5px;padding:5px 10px;border-radius:20px;cursor:pointer;
    transition:all .18s;
  }
  .tw-chip:hover{border-color:#0ea5e9;color:#0ea5e9;background:rgba(14,165,233,.07);}

  /* ── TYPING INDICATOR ── */
  #tw-typing{display:none;align-items:center;gap:8px;}
  #tw-typing.on{display:flex;}
  .tw-dots{
    background:#111c2e;border:1px solid #1e3048;
    border-radius:14px;border-top-left-radius:3px;
    padding:10px 14px;display:flex;gap:4px;align-items:center;
  }
  .tw-dots span{width:6px;height:6px;background:#0ea5e9;border-radius:50%;animation:tw-bounce 1.2s infinite;}
  .tw-dots span:nth-child(2){animation-delay:.2s;}
  .tw-dots span:nth-child(3){animation-delay:.4s;}
  @keyframes tw-bounce{0%,80%,100%{transform:translateY(0);opacity:.4;}40%{transform:translateY(-6px);opacity:1;}}

  /* ── BUBBLES ── */
  .tw-msg{display:flex;gap:8px;animation:tw-in .22s ease forwards;}
  @keyframes tw-in{from{opacity:0;transform:translateY(8px);}to{opacity:1;transform:translateY(0);}}
  .tw-msg.user{flex-direction:row-reverse;}
  .tw-av2{
    width:28px;height:28px;border-radius:50%;flex-shrink:0;
    display:flex;align-items:center;justify-content:center;font-size:13px;margin-top:2px;
  }
  .tw-msg.bot .tw-av2{background:linear-gradient(135deg,#0ea5e9,#6366f1);}
  .tw-msg.user .tw-av2{background:#1a2d47;}
  .tw-bubble{
    max-width:80%;padding:9px 13px;border-radius:16px;
    font-size:13px;line-height:1.6;color:#dde4ef;white-space:pre-wrap;word-break:break-word;
  }
  .tw-msg.bot .tw-bubble{background:#111c2e;border:1px solid #1e3048;border-top-left-radius:3px;}
  .tw-msg.user .tw-bubble{background:linear-gradient(135deg,#1d4ed8,#2563eb);border-top-right-radius:3px;}
  .tw-time{font-size:10px;color:#374151;margin-top:3px;padding:0 2px;}
  .tw-msg.user .tw-time{text-align:right;}

  /* ── CHURN ALERT CARD ── */
  .tw-alert-card{
    background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.3);
    border-radius:12px;padding:10px 12px;
    display:flex;flex-direction:column;gap:6px;
  }
  .tw-alert-title{font-size:12px;font-weight:700;color:#ef4444;}
  .tw-alert-body{font-size:12px;color:#94a3b8;line-height:1.5;}
  .tw-alert-btn{
    align-self:flex-start;background:linear-gradient(135deg,#dc2626,#b91c1c);
    border:none;border-radius:8px;color:#fff;font-size:11px;font-weight:600;
    padding:5px 12px;cursor:pointer;transition:opacity .2s;
  }
  .tw-alert-btn:hover{opacity:.85;}

  /* ── INPUT AREA ── */
  #tw-inputarea{
    flex-shrink:0;padding:10px 12px;
    background:#08111e;border-top:1px solid #1a2d47;
    display:flex;gap:8px;align-items:flex-end;
  }
  #tw-input{
    flex:1;background:#111c2e;border:1px solid #1e3048;border-radius:12px;
    padding:9px 13px;color:#e2e8f0;font-size:13px;font-family:'DM Sans',sans-serif;
    resize:none;min-height:40px;max-height:110px;outline:none;
    transition:border-color .2s;line-height:1.5;
  }
  #tw-input::placeholder{color:#374151;}
  #tw-input:focus{border-color:#0ea5e9;}
  #tw-voice{
    width:38px;height:38px;border-radius:10px;border:1px solid #1e3048;
    background:none;cursor:pointer;display:flex;align-items:center;justify-content:center;
    color:#64748b;transition:all .2s;flex-shrink:0;
  }
  #tw-voice:hover{border-color:#0ea5e9;color:#0ea5e9;}
  #tw-voice.listening{border-color:#ef4444;color:#ef4444;background:rgba(239,68,68,.1);animation:tw-pulse 1s infinite;}
  #tw-send{
    width:38px;height:38px;border-radius:10px;border:none;
    background:linear-gradient(135deg,#0ea5e9,#6366f1);
    cursor:pointer;display:flex;align-items:center;justify-content:center;
    flex-shrink:0;transition:all .2s;
  }
  #tw-send:hover{transform:scale(1.08);}
  #tw-send:disabled{opacity:.35;cursor:not-allowed;transform:none;}

  /* ── FOOTER ── */
  #tw-foot{
    flex-shrink:0;text-align:center;font-size:10px;color:#1e3048;
    padding:5px;background:#08111e;border-top:1px solid #0c1524;
  }

  /* ── RESPONSIVE ── */
  @media(max-width:440px){
    #tw-win{width:calc(100vw - 16px);right:8px;bottom:82px;height:72vh;}
    #tw-fab{bottom:16px;right:16px;}
  }
  `;

  // ── HTML ─────────────────────────────────────────────────────
  const HTML = `
  <div id="tw">
    <button id="tw-fab" aria-label="Chat with Telly">
      <span class="ic ic-chat">
        <svg width="24" height="24" fill="none" viewBox="0 0 24 24" stroke="white" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round"
            d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
        </svg>
      </span>
      <span class="ic ic-x">
        <svg width="20" height="20" fill="none" viewBox="0 0 24 24" stroke="white" stroke-width="2.5">
          <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
        </svg>
      </span>
      <span id="tw-badge"></span>
    </button>

    <div id="tw-win">
      <!-- Header -->
      <div id="tw-header">
        <div id="tw-av">🤖</div>
        <div id="tw-info">
          <h3>Telly — TelcoSmart AI</h3>
          <p>● Online · يتكلم عربي وإنجليزي</p>
        </div>
        <div id="tw-hbtns">
          <button class="tw-hbtn" id="tw-export-btn" title="Export chat">⬇ Export</button>
          <button class="tw-hbtn" id="tw-clear-btn">✕ Clear</button>
        </div>
      </div>

      <!-- Customer Lookup -->
      <div id="tw-lookup">
        <svg width="14" height="14" fill="none" viewBox="0 0 24 24" stroke="#64748b" stroke-width="2" style="flex-shrink:0">
          <path stroke-linecap="round" stroke-linejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
        </svg>
        <input id="tw-cid" type="number" placeholder="Customer ID (رقم العميل)" min="1"/>
        <button id="tw-lookup-btn">Lookup</button>
      </div>

      <!-- Customer Tag (shown after lookup) -->
      <div id="tw-customer-tag">
        <span id="tw-customer-info">Customer #1</span>
        <span id="tw-risk-pill" class="risk-pill risk-loyal">🟢 Loyal</span>
        <button id="tw-remove-customer" title="Remove">✕</button>
      </div>

      <!-- Messages + typing indicator INSIDE -->
      <div id="tw-msgs">
        <div id="tw-faqs"></div>
        <!-- messages appended here -->
        <div id="tw-typing">
          <div class="tw-av2" style="background:linear-gradient(135deg,#0ea5e9,#6366f1);width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;flex-shrink:0;">🤖</div>
          <div class="tw-dots"><span></span><span></span><span></span></div>
        </div>
      </div>

      <!-- Input -->
      <div id="tw-inputarea">
        <textarea id="tw-input" placeholder="اكتب رسالتك... / Type your message..." rows="1"></textarea>
        <button id="tw-voice" title="Voice input">
          <svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round"
              d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"/>
          </svg>
        </button>
        <button id="tw-send" disabled>
          <svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="white" stroke-width="2.5">
            <path stroke-linecap="round" stroke-linejoin="round" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
          </svg>
        </button>
      </div>

      <div id="tw-foot">Powered by Claude AI · TelcoSmart © 2025</div>
    </div>
  </div>`;

  // ── INIT ─────────────────────────────────────────────────────
  function init() {
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
    document.body.insertAdjacentHTML("beforeend", HTML);

    buildFAQs();
    bindEvents();
    initVoice();
    setTimeout(showWelcome, 700);
  }

  // ── FAQ CHIPS ────────────────────────────────────────────────
  function buildFAQs() {
    const c = document.getElementById("tw-faqs");
    FAQS.forEach(q => {
      const btn = document.createElement("button");
      btn.className = "tw-chip";
      btn.textContent = q;
      btn.onclick = () => { hideFAQs(); send(q); };
      c.appendChild(btn);
    });
  }
  function hideFAQs() {
    const f = document.getElementById("tw-faqs");
    if (f) f.style.display = "none";
  }

  // ── EVENTS ───────────────────────────────────────────────────
  function bindEvents() {
    document.getElementById("tw-fab").onclick = toggle;
    document.getElementById("tw-send").onclick = () => submit();
    document.getElementById("tw-clear-btn").onclick = clearChat;
    document.getElementById("tw-export-btn").onclick = exportChat;
    document.getElementById("tw-voice").onclick = toggleVoice;
    document.getElementById("tw-lookup-btn").onclick = lookupCustomer;
    document.getElementById("tw-remove-customer").onclick = removeCustomer;

    const inp = document.getElementById("tw-input");
    inp.addEventListener("input", () => {
      inp.style.height = "auto";
      inp.style.height = Math.min(inp.scrollHeight, 110) + "px";
      document.getElementById("tw-send").disabled = !inp.value.trim();
    });
    inp.addEventListener("keydown", e => {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); submit(); }
    });

    document.getElementById("tw-cid").addEventListener("keydown", e => {
      if (e.key === "Enter") lookupCustomer();
    });
  }

  // ── TOGGLE ───────────────────────────────────────────────────
  function toggle() {
    isOpen = !isOpen;
    document.getElementById("tw-fab").classList.toggle("open", isOpen);
    document.getElementById("tw-win").classList.toggle("open", isOpen);
    if (isOpen) {
      clearBadge();
      setTimeout(() => document.getElementById("tw-input").focus(), 320);
    }
  }

  // ── WELCOME ──────────────────────────────────────────────────
  function showWelcome() {
    addMsg("bot",
      "مرحباً! أنا Telly، مساعدك الذكي من TelcoSmart 👋\n" +
      "Hello! I'm Telly, your TelcoSmart AI assistant 👋\n\n" +
      "أكتب سؤالك أو اختار من الاقتراحات أدناه 👇\n" +
      "Type your question or pick a suggestion below 👇"
    );
    bump();
  }

  // ── SUBMIT ───────────────────────────────────────────────────
  function submit() {
    const inp = document.getElementById("tw-input");
    const text = inp.value.trim();
    if (!text || isBusy) return;
    inp.value = "";
    inp.style.height = "auto";
    document.getElementById("tw-send").disabled = true;
    send(text);
  }

  // ── SEND ─────────────────────────────────────────────────────
  async function send(text) {
    if (isBusy) return;
    hideFAQs();

    addMsg("user", text);
    history.push({ role: "user", content: text });
    showTyping();
    isBusy = true;

    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          history: history.slice(-14, -1),
          customer_context: customerCtx
        })
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `HTTP ${res.status}`);
      }

      const data = await res.json();
      const reply = data.reply || "Sorry, no response.";
      hideTyping();
      addMsg("bot", reply);
      history.push({ role: "assistant", content: reply });

      if (!isOpen) bump();

    } catch (err) {
      hideTyping();
      const isAr = /[\u0600-\u06FF]/.test(text);
      const msg = isAr
        ? `⚠️ تعذّر الاتصال بالخادم.\n\nتأكد من:\n• تشغيل الـ API: uvicorn src.api.main:app --reload\n• تثبيت المكتبة: pip install anthropic\n• ضبط المفتاح: ANTHROPIC_API_KEY`
        : `⚠️ Could not connect to API server.\n\nMake sure:\n• API is running: uvicorn src.api.main:app --reload\n• SDK installed: pip install anthropic\n• Key set: ANTHROPIC_API_KEY`;
      addMsg("bot", msg);
    } finally {
      isBusy = false;
    }
  }

  // ── ADD MESSAGE ──────────────────────────────────────────────
  // ✅ FIX: insertBefore #tw-typing which is NOW INSIDE #tw-msgs
  function addMsg(role, text) {
    const msgs = document.getElementById("tw-msgs");
    const typing = document.getElementById("tw-typing");

    const wrap = document.createElement("div");
    wrap.className = `tw-msg ${role}`;

    const time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    wrap.innerHTML = `
      <div class="tw-av2">${role === "bot" ? "🤖" : "👤"}</div>
      <div>
        <div class="tw-bubble">${esc(text)}</div>
        <div class="tw-time">${time}</div>
      </div>`;

    // typing is a child of msgs → insertBefore works correctly ✅
    msgs.insertBefore(wrap, typing);
    scrollBottom();
  }

  function addAlertCard(title, body, btnLabel, btnAction) {
    const msgs = document.getElementById("tw-msgs");
    const typing = document.getElementById("tw-typing");
    const card = document.createElement("div");
    card.className = "tw-alert-card";
    card.innerHTML = `
      <div class="tw-alert-title">${title}</div>
      <div class="tw-alert-body">${body}</div>
      <button class="tw-alert-btn">${btnLabel}</button>`;
    card.querySelector(".tw-alert-btn").onclick = btnAction;
    msgs.insertBefore(card, typing);
    scrollBottom();
  }

  // ── TYPING ───────────────────────────────────────────────────
  function showTyping() {
    document.getElementById("tw-typing").classList.add("on");
    scrollBottom();
  }
  function hideTyping() {
    document.getElementById("tw-typing").classList.remove("on");
  }

  // ── CUSTOMER LOOKUP ──────────────────────────────────────────
  async function lookupCustomer() {
    const id = document.getElementById("tw-cid").value.trim();
    if (!id) return;

    const btn = document.getElementById("tw-lookup-btn");
    btn.textContent = "...";
    btn.disabled = true;

    try {
      const res = await fetch(`${API}/customer/${id}`);
      if (!res.ok) throw new Error("Not found");
      const data = await res.json();
      customerCtx = data;

      // Show customer tag
      document.getElementById("tw-customer-info").textContent =
        `Customer #${data.id} · ${data.contract_type} · $${data.monthly_charges}/mo`;
      const pill = document.getElementById("tw-risk-pill");
      const label = data.risk_label || "";
      pill.textContent = label;
      pill.className = "risk-pill " + (
        label.includes("Loyal") ? "risk-loyal" :
        label.includes("At Risk") ? "risk-atrisk" : "risk-high"
      );
      document.getElementById("tw-customer-tag").style.display = "flex";
      document.getElementById("tw-lookup").style.display = "none";

      // Auto-message + churn alert if high risk
      addMsg("bot",
        `✅ تم تحميل بيانات العميل #${data.id}\n` +
        `✅ Loaded customer #${data.id} — ${data.contract_type} contract, ` +
        `${data.tenure} months tenure.\n\nكيف يمكنني مساعدتك؟ / How can I help?`
      );

      if (data.prediction === 1 || data.probability >= 0.5) {
        setTimeout(() => {
          addAlertCard(
            "🔴 High Churn Risk Detected",
            `Customer #${data.id} has a ${Math.round(data.probability * 100)}% churn probability. ` +
            `Consider offering a retention package to retain this customer.`,
            "💬 Ask Telly for retention tips",
            () => send(`Customer #${data.id} is at high churn risk (${Math.round(data.probability * 100)}%). What retention offers should I suggest?`)
          );
        }, 500);
      }

    } catch {
      addMsg("bot",
        `⚠️ لم يتم العثور على عميل برقم #${id}\n` +
        `Customer ID #${id} not found. Please check the ID and try again.`
      );
    } finally {
      btn.textContent = "Lookup";
      btn.disabled = false;
    }
  }

  function removeCustomer() {
    customerCtx = null;
    document.getElementById("tw-customer-tag").style.display = "none";
    document.getElementById("tw-lookup").style.display = "flex";
    document.getElementById("tw-cid").value = "";
  }

  // ── VOICE INPUT ──────────────────────────────────────────────
  function initVoice() {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      document.getElementById("tw-voice").style.display = "none";
      return;
    }
    recognition = new SpeechRec();
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onresult = e => {
      const t = e.results[0][0].transcript;
      const inp = document.getElementById("tw-input");
      inp.value = t;
      inp.dispatchEvent(new Event("input"));
      stopVoice();
    };
    recognition.onerror = () => stopVoice();
    recognition.onend = () => stopVoice();
  }

  function toggleVoice() {
    if (!recognition) return;
    if (isListening) { stopVoice(); return; }

    // Auto-detect language from last user message or default to Arabic
    const lastUserMsg = history.filter(m => m.role === "user").slice(-1)[0];
    const hasArabic = lastUserMsg && /[\u0600-\u06FF]/.test(lastUserMsg.content);
    recognition.lang = hasArabic ? "ar-EG" : "en-US";

    recognition.start();
    isListening = true;
    document.getElementById("tw-voice").classList.add("listening");
    document.getElementById("tw-voice").title = "Stop recording / إيقاف التسجيل";
  }

  function stopVoice() {
    try { if (recognition) recognition.stop(); } catch {}
    isListening = false;
    const vb = document.getElementById("tw-voice");
    if (vb) { vb.classList.remove("listening"); vb.title = "Voice input"; }
  }

  // ── EXPORT CHAT ──────────────────────────────────────────────
  function exportChat() {
    if (!history.length) return;
    const lines = [
      "TelcoSmart — Telly Chat Export",
      "================================",
      `Date: ${new Date().toLocaleString()}`,
      customerCtx ? `Customer: #${customerCtx.id} · ${customerCtx.contract_type} · Risk: ${customerCtx.risk_label}` : "",
      "================================\n",
      ...history.map(m => `[${m.role.toUpperCase()}]\n${m.content}\n`)
    ].filter(Boolean);

    const blob = new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `telly-chat-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }

  // ── CLEAR ────────────────────────────────────────────────────
  function clearChat() {
    history = [];
    const msgs = document.getElementById("tw-msgs");
    const faqs = document.getElementById("tw-faqs");
    const typing = document.getElementById("tw-typing");

    // Remove all messages (but keep faqs + typing)
    [...msgs.children].forEach(c => {
      if (c !== faqs && c !== typing) c.remove();
    });

    faqs.style.display = "flex";
    showWelcome();
  }

  // ── BADGE ────────────────────────────────────────────────────
  function bump() {
    if (isOpen) return;
    unreadCount++;
    const b = document.getElementById("tw-badge");
    b.textContent = unreadCount > 9 ? "9+" : unreadCount;
    b.style.display = "flex";
  }
  function clearBadge() {
    unreadCount = 0;
    document.getElementById("tw-badge").style.display = "none";
  }

  // ── HELPERS ──────────────────────────────────────────────────
  function scrollBottom() {
    const m = document.getElementById("tw-msgs");
    setTimeout(() => { if (m) m.scrollTop = m.scrollHeight; }, 60);
  }
  function esc(t) {
    return t
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/\n/g, "<br>");
  }

  // ── BOOTSTRAP ────────────────────────────────────────────────
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
