/* KOBLLUX · MetaLux ↔ KOBΦ-NODE bridge
 * Additive companion module. Does not modify the source HTML.
 * Local-first, asynchronous, fail-soft. No API keys are embedded.
 */
(function (root) {
  "use strict";
  const CFG = Object.freeze({
    localBase: "http://127.0.0.1:3697",
    externalBase: "",
    timeoutMs: 4500,
    memoryKey: "KOBLLUX_META_LUX_NODE_MEMORY_V1",
    queueKey: "KOBLLUX_META_LUX_NODE_QUEUE_V1",
    schema: "kobllux.met alux.bridge.v1"
  });
  const now = () => new Date().toISOString();
  const safeParse = (s, fallback) => { try { return JSON.parse(s); } catch (_) { return fallback; } };
  const read = (k, fallback) => {
    try { return safeParse(root.localStorage.getItem(k) || "", fallback); }
    catch (_) { return fallback; }
  };
  const write = (k, v) => {
    try { root.localStorage.setItem(k, JSON.stringify(v)); return true; }
    catch (_) { return false; }
  };
  async function request(base, path, payload) {
    if (!base) throw new Error("endpoint_not_configured");
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), CFG.timeoutMs);
    try {
      const res = await fetch(base.replace(/\/$/, "") + path, {
        method: payload ? "POST" : "GET",
        headers: payload ? { "content-type": "application/json" } : {},
        body: payload ? JSON.stringify(payload) : undefined,
        signal: ctl.signal,
        cache: "no-store"
      });
      if (!res.ok) throw new Error("http_" + res.status);
      return await res.json();
    } finally { clearTimeout(timer); }
  }
  function localAppend(record) {
    const rows = read(CFG.memoryKey, []);
    rows.push(record);
    const ok = write(CFG.memoryKey, rows);
    return { stored: ok, count: rows.length };
  }
  function queue(record, reason) {
    const q = read(CFG.queueKey, []);
    q.push({ record, reason, queued_at: now() });
    write(CFG.queueKey, q);
    return q.length;
  }
  async function health() {
    try { return { mode: "LOCAL", data: await request(CFG.localBase, "/health") }; }
    catch (e) { return { mode: "LOCAL_UNAVAILABLE", error: String(e.message || e) }; }
  }
  async function submit(text, meta = {}) {
    const record = {
      schema: "kobllux.met alux.memory.record.v1".replace(" ", ""),
      id: (root.crypto && root.crypto.randomUUID) ? root.crypto.randomUUID() : "kblx-" + Date.now(),
      created_at: now(),
      source: "MetaLux-Codex / kobllux_v3_1798514510969.html",
      text: String(text || ""),
      meta: Object.assign({ law: "VERDADE × INTEGRAR ÷ Δ = ∞" }, meta)
    };
    const local = localAppend(record);
    const results = { local, node: null, external: null, queued: false };
    try { results.node = await request(CFG.localBase, "/phi", { sinal: "META_LUX", texto: record.text, meta: record.meta }); }
    catch (e) { results.node = { status: "UNAVAILABLE", error: String(e.message || e) }; }
    if (CFG.externalBase) {
      try { results.external = await request(CFG.externalBase, "/memory/ingest", record); }
      catch (e) { results.external = { status: "UNAVAILABLE", error: String(e.message || e) }; }
    }
    if (!local.stored || results.node?.status === "UNAVAILABLE" ||
        (CFG.externalBase && results.external?.status === "UNAVAILABLE")) {
      results.queued = true;
      results.queue_depth = queue(record, "one_or_more_targets_unavailable");
    }
    return { status: "KOBLLUX_HYBRID_SUBMITTED", record, results };
  }
  async function flushQueue() {
    const q = read(CFG.queueKey, []);
    const remaining = [];
    const sent = [];
    for (const item of q) {
      try {
        const r = await request(CFG.localBase, "/phi", {
          sinal: "META_LUX_REPLAY", texto: item.record.text, meta: item.record.meta
        });
        sent.push({ id: item.record.id, result: r });
      } catch (e) { remaining.push(item); }
    }
    write(CFG.queueKey, remaining);
    return { sent: sent.length, pending: remaining.length, results: sent };
  }
  async function snapshot() {
    const [node] = await Promise.all([health()]);
    return {
      schema: "kobllux.met alux.bridge.snapshot.v1".replace(" ", ""),
      generated_at: now(),
      law: "VERDADE × INTEGRAR ÷ Δ = ∞",
      node,
      local_records: read(CFG.memoryKey, []).length,
      queued_records: read(CFG.queueKey, []).length,
      external_configured: Boolean(CFG.externalBase)
    };
  }
  root.KOBLLUX_NODE_BRIDGE = Object.freeze({ health, submit, flushQueue, snapshot });
})(window);
