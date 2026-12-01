/* TapeScope — live, read-only explorer for TapeOut on X Layer mainnet.
 * Every value rendered comes from an eth_call made by this page against the
 * public X Layer RPC. No wallet, no keys, no writes. Selectors are documented
 * in docs/ABI-NOTES.md; each was verified live against mainnet before shipping.
 */
"use strict";

const RPC_URLS = ["https://rpc.xlayer.tech", "https://xlayerrpc.okx.com"];
const TESTNET_RPC = "https://testrpc.xlayer.tech";
const FACTORY = "0x1f09daefa827f02cbb40967cc91b259763760761";
const MARKET = "0xd89f358c48a7B632c9845af2a02A32eB90DD75DB";
const IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc";
/* TapeScopeRegistry on X Layer testnet (1952). null = deployment staged, see README. */
const REGISTRY_ADDRESS = "0x56e38555babf525eb1a65b9ffb4f8589d1d13335";

const SEL = {
  cpuCount: "0xa94da8a7", cpuAt: "0x4bc7cbbd", isCPU: "0x5f5a364f",
  deployFee: "0xeb2a5d2c", protocolFee: "0xb0e21e8a", isSealed: "0x631f9852",
  owner: "0x8da5cb5b", transistorBeacon: "0xb3746a25", circuitBeacon: "0xddcb22fa",
  name: "0x06fdde03", nextId: "0x61b8ce8c", tapeoutFee: "0xadfb2b69",
  transistors: "0x6fbd1719", ownerOf: "0x6352211e",
  mintPrice: "0x6817c76c", minted: "0x4f02c420", supplyCap: "0x8f770ad0",
  creator: "0x02d05d3f", feeBps: "0x24a9d853", nextListingId: "0xaaccf1ec",
  attestationCount: "0xa15b9321"
};

const $ = (id) => document.getElementById(id);
let rpcId = 0;

async function rpcRequest(method, params, urls = RPC_URLS) {
  let lastErr;
  for (const url of urls) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 12000);
    try {
      const r = await fetch(url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ jsonrpc: "2.0", id: ++rpcId, method, params }),
        signal: ctrl.signal
      });
      if (r.status === 429) throw new Error("RPC rate limited (429) — wait a moment and refresh");
      if (!r.ok) throw new Error("HTTP " + r.status);
      const j = await r.json();
      if (j.error) throw new Error(j.error.message || "RPC error");
      return j.result;
    } catch (e) {
      lastErr = e;
      if (/rate limited|execution reverted/i.test(e.message)) throw e;
    } finally { clearTimeout(timer); }
  }
  throw lastErr || new Error("RPC unavailable");
}

const call = (to, data, block) => rpcRequest("eth_call", [{ to, data }, block]);
const u256 = (n) => BigInt(n).toString(16).padStart(64, "0");
const addrArg = (a) => a.toLowerCase().replace(/^0x/, "").padStart(64, "0");

function asUint(raw) { return BigInt(raw); }
function asAddr(raw) { return "0x" + raw.slice(-40); }
function asBool(raw) { return BigInt(raw) !== 0n; }
function asString(raw) {
  const b = raw.slice(2);
  const off = Number(BigInt("0x" + b.slice(0, 64)));
  const len = Number(BigInt("0x" + b.slice(off * 2, off * 2 + 64)));
  const hex = b.slice(off * 2 + 64, off * 2 + 64 + len * 2);
  const bytes = new Uint8Array(hex.match(/.{2}/g).map((h) => parseInt(h, 16)));
  return new TextDecoder().decode(bytes);
}
async function readUint(to, sel, block, arg = "") { return asUint(await call(to, sel + arg, block)); }
async function readAddr(to, sel, block, arg = "") { return asAddr(await call(to, sel + arg, block)); }
async function readBool(to, sel, block) { return asBool(await call(to, sel, block)); }
async function implOf(addr, block) {
  const out = await rpcRequest("eth_getStorageAt", [addr, IMPL_SLOT, block]);
  return asAddr(out);
}

/* tiny concurrency pool */
async function pool(items, size, fn) {
  const out = new Array(items.length);
  let i = 0;
  async function worker() {
    while (i < items.length) {
      const idx = i++;
      try { out[idx] = await fn(items[idx], idx); }
      catch (e) { out[idx] = { error: e.message }; }
    }
  }
  await Promise.all(Array.from({ length: Math.min(size, items.length) }, worker));
  return out;
}

const fmtInt = (n) => n.toLocaleString("en-US");
function fmt18(v) {
  const s = v.toString().padStart(19, "0");
  const whole = s.slice(0, -18), frac = s.slice(-18).replace(/0+$/, "");
  return frac ? whole + "." + frac : whole;
}
const short = (a) => a.slice(0, 6) + "…" + a.slice(-4);
const oklink = (a) => `https://www.oklink.com/xlayer/address/${a}`;
const addrLink = (a) => `<a class="mono" href="${oklink(a)}" target="_blank" rel="noopener">${a}</a>`;
const kv = (k, v) => `<tr><td class="k">${k}</td><td>${v}</td></tr>`;

let BLOCK = "latest";
let cpuCount = 0;
let loaded = 0;
const PAGE = 25;
const procCache = new Map();

async function loadProcessor(i, block) {
  if (procCache.has(i)) return procCache.get(i);
  const address = await readAddr(FACTORY, SEL.cpuAt, block, u256(i));
  const [name, nextId, transistors] = await Promise.all([
    call(address, SEL.name, block).then(asString).catch(() => "(unnamed)"),
    readUint(address, SEL.nextId, block),
    readAddr(address, SEL.transistors, block)
  ]);
  const [creator, minted, supplyCap] = await Promise.all([
    readAddr(transistors, SEL.creator, block),
    readUint(transistors, SEL.minted, block),
    readUint(transistors, SEL.supplyCap, block)
  ]);
  const p = { index: i, address, name, nextId, transistors, creator, minted, supplyCap };
  procCache.set(i, p);
  return p;
}

function renderRow(p) {
  const tr = document.createElement("tr");
  tr.className = "clickable";
  tr.dataset.index = p.index;
  tr.innerHTML =
    `<td class="num">${p.index}</td><td>${escapeHtml(p.name)}</td>` +
    `<td class="mono">${short(p.address)}</td>` +
    `<td class="num">${fmtInt(Number(p.nextId) - 1)}</td>` +
    `<td class="mono">${short(p.creator)}</td>` +
    `<td class="num">${fmtInt(p.minted.toString())} / ${fmtInt(p.supplyCap.toString())}</td>`;
  tr.addEventListener("click", () => showDetail(p, tr));
  return tr;
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function loadMore() {
  const btn = $("load-more");
  btn.disabled = true;
  const tbody = $("proc-table").querySelector("tbody");
  if (loaded === 0) tbody.innerHTML = "";
  const end = Math.min(loaded + PAGE, cpuCount);
  const idxs = [];
  for (let i = loaded; i < end; i++) idxs.push(i);
  $("proc-progress").textContent = `Loading processors ${loaded}–${end - 1} of ${cpuCount}…`;
  const rows = await pool(idxs, 4, (i) => loadProcessor(i, BLOCK));
  for (const p of rows) {
    if (p && !p.error) tbody.appendChild(renderRow(p));
  }
  loaded = end;
  $("proc-progress").textContent = `${loaded} of ${cpuCount} processors loaded.`;
  btn.disabled = loaded >= cpuCount;
  btn.textContent = loaded >= cpuCount ? "All processors loaded" : "Load more processors";
}

async function showDetail(p, tr) {
  document.querySelectorAll("#proc-table tr.sel").forEach((x) => x.classList.remove("sel"));
  if (tr) tr.classList.add("sel");
  const box = $("proc-detail");
  box.innerHTML = `<p><span class="spin"></span> Loading full detail for processor #${p.index}…</p>`;
  try {
    const [fee, mintPrice, tProtocolFee] = await Promise.all([
      readUint(p.address, SEL.tapeoutFee, BLOCK),
      readUint(p.transistors, SEL.mintPrice, BLOCK),
      readUint(p.transistors, SEL.protocolFee, BLOCK)
    ]);
    box.innerHTML =
      `<h3 style="margin:14px 0 6px">Processor #${p.index} — ${escapeHtml(p.name)}</h3>` +
      `<table><tbody>` +
      kv("Processor (circuit) contract", addrLink(p.address)) +
      kv("Circuits taped out", `${fmtInt(Number(p.nextId) - 1)} (next circuit ID: ${p.nextId})`) +
      kv("Creator", addrLink(p.creator)) +
      kv("Tape-out fee (TAPEOUT_FEE)", `${fmt18(fee)} <span class="small">(18-decimal on-chain units; raw ${fee})</span>`) +
      kv("Transistor token contract", addrLink(p.transistors)) +
      kv("Transistors minted / cap", `${fmtInt(p.minted.toString())} / ${fmtInt(p.supplyCap.toString())}`) +
      kv("Transistor mint price", `${fmt18(mintPrice)} <span class="small">(18-decimal on-chain units; raw ${mintPrice})</span>`) +
      kv("Transistor protocol fee", `${fmt18(tProtocolFee)} <span class="small">(18-decimal on-chain units; raw ${tProtocolFee})</span>`) +
      `</tbody></table>` +
      `<p class="small">Verify this address any time with the <i>Verify a processor address</i> tool — it must return “registered” from the factory itself.</p>`;
  } catch (e) {
    box.innerHTML = `<p class="err">Detail read failed: ${escapeHtml(e.message)}</p>`;
  }
}

async function scanTotals() {
  const el = $("st-circuits");
  const info = $("scan-info");
  let total = 0n, done = 0;
  const idxs = Array.from({ length: cpuCount }, (_, i) => i);
  try {
    await pool(idxs, 4, async (i) => {
      const address = procCache.get(i)?.address ?? (await readAddr(FACTORY, SEL.cpuAt, BLOCK, u256(i)));
      const nextId = procCache.get(i)?.nextId ?? (await readUint(address, SEL.nextId, BLOCK));
      total += nextId - 1n;
      done++;
      if (done % 25 === 0 || done === cpuCount) {
        el.textContent = fmtInt(total.toString());
        info.textContent = `Circuit scan: ${done}/${cpuCount} processors`;
      }
    });
    info.textContent = `Circuit scan complete at block ${BLOCK === "latest" ? "" : BLOCK}.`;
  } catch (e) {
    info.textContent = "Circuit scan paused: " + e.message;
  }
}

async function refresh() {
  $("net-status").textContent = "Connecting to X Layer mainnet RPC…";
  try {
    const chainId = Number(BigInt(await rpcRequest("eth_chainId", [])));
    if (chainId !== 196) throw new Error("Unexpected chain ID " + chainId);
    BLOCK = await rpcRequest("eth_blockNumber", []);
    const blockNum = Number(BigInt(BLOCK));
    $("net-status").textContent = "Live — X Layer mainnet (chain 196)";
    $("block-info").textContent = `Reads pinned to block ${fmtInt(blockNum)}`;

    const [count, deployFee, protocolFee, fSealed, fOwner, fImpl, tBeacon, cBeacon,
           mFee, mNext, mSealed, mOwner, mImpl] = await Promise.all([
      readUint(FACTORY, SEL.cpuCount, BLOCK),
      readUint(FACTORY, SEL.deployFee, BLOCK),
      readUint(FACTORY, SEL.protocolFee, BLOCK),
      readBool(FACTORY, SEL.isSealed, BLOCK),
      readAddr(FACTORY, SEL.owner, BLOCK),
      implOf(FACTORY, BLOCK),
      readAddr(FACTORY, SEL.transistorBeacon, BLOCK),
      readAddr(FACTORY, SEL.circuitBeacon, BLOCK),
      readUint(MARKET, SEL.feeBps, BLOCK),
      readUint(MARKET, SEL.nextListingId, BLOCK),
      readBool(MARKET, SEL.isSealed, BLOCK),
      readAddr(MARKET, SEL.owner, BLOCK),
      implOf(MARKET, BLOCK)
    ]);
    cpuCount = Number(count);
    $("st-processors").textContent = fmtInt(cpuCount);
    $("st-market-fee").textContent = (Number(mFee) / 100).toString() + "%";
    $("st-listings").textContent = fmtInt(mNext.toString());

    $("factory-table").querySelector("tbody").innerHTML =
      kv("Contract", addrLink(FACTORY)) +
      kv("Registered processors", fmtInt(cpuCount)) +
      kv("Processor deploy fee", `${fmtInt(deployFee.toString())} <span class="small">(raw on-chain value, unit as stored)</span>`) +
      kv("Protocol fee", `${fmtInt(protocolFee.toString())} <span class="small">(raw on-chain value, unit as stored)</span>`) +
      kv("Sealed (config frozen)", fSealed ? '<span class="ok">Yes</span>' : '<span class="warn">No — owner can still change configuration</span>') +
      kv("Owner", addrLink(fOwner)) +
      kv("Current implementation (EIP-1967)", addrLink(fImpl)) +
      kv("Transistor beacon", addrLink(tBeacon)) +
      kv("Circuit beacon", addrLink(cBeacon));

    $("market-table").querySelector("tbody").innerHTML =
      kv("Contract", addrLink(MARKET)) +
      kv("Market fee", `${mFee} bps (${Number(mFee) / 100}%)`) +
      kv("Next listing ID", fmtInt(mNext.toString())) +
      kv("Sealed (config frozen)", mSealed ? '<span class="ok">Yes</span>' : '<span class="warn">No — owner can still change configuration</span>') +
      kv("Owner", addrLink(mOwner)) +
      kv("Current implementation (EIP-1967)", addrLink(mImpl));

    loaded = 0; procCache.clear();
    await loadMore();
    scanTotals();
  } catch (e) {
    $("net-status").innerHTML = `<span class="bad">RPC read failed: ${escapeHtml(e.message)}</span>`;
  }
}

async function circuitLookup() {
  const out = $("lk-result");
  const idx = Number($("lk-index").value);
  const cid = Number($("lk-circuit").value);
  out.innerHTML = `<span class="spin"></span> Reading…`;
  try {
    if (!Number.isInteger(idx) || idx < 0 || idx >= cpuCount) throw new Error(`Processor index must be 0–${cpuCount - 1}`);
    if (!Number.isInteger(cid) || cid < 1) throw new Error("Circuit IDs start at 1");
    const p = await loadProcessor(idx, BLOCK);
    if (BigInt(cid) >= p.nextId) {
      out.innerHTML = `<span class="bad">Circuit #${cid} does not exist</span> in processor #${idx} (“${escapeHtml(p.name)}”) — it holds circuits 1–${Number(p.nextId) - 1}.`;
      return;
    }
    const holder = await readAddr(p.address, SEL.ownerOf, BLOCK, u256(cid));
    out.innerHTML =
      `<span class="ok">Circuit exists.</span> Processor #${idx} “${escapeHtml(p.name)}”, circuit #${cid}:<br>` +
      `Current holder: ${addrLink(holder)}<br>` +
      `<span class="small">Processor contract: ${addrLink(p.address)} · read at the pinned block.</span>`;
  } catch (e) {
    out.innerHTML = `<span class="bad">Lookup failed: ${escapeHtml(e.message)}</span>`;
  }
}

async function verifyAddress() {
  const out = $("vf-result");
  const a = $("vf-addr").value.trim();
  if (!/^0x[0-9a-fA-F]{40}$/.test(a)) { out.innerHTML = `<span class="bad">That is not a valid 0x address.</span>`; return; }
  out.innerHTML = `<span class="spin"></span> Asking the factory…`;
  try {
    const is = asBool(await call(FACTORY, SEL.isCPU + addrArg(a), BLOCK));
    out.innerHTML = is
      ? `<span class="ok">Registered.</span> The TapeOut factory itself confirms ${addrLink(a)} is a processor it created.`
      : `<span class="bad">Not a TapeOut processor.</span> The factory has no record of ${escapeHtml(a)} — treat any “TapeOut” claim for this address as unverified.`;
  } catch (e) {
    out.innerHTML = `<span class="bad">Verification failed: ${escapeHtml(e.message)}</span>`;
  }
}

async function registryStatus() {
  const el = $("attest-status");
  if (!REGISTRY_ADDRESS) {
    el.innerHTML =
      `<b>Status: deployment staged.</b> The registry contract is built and fully test-proven ` +
      `(10/10 Foundry tests, deploy pipeline rehearsed end-to-end on a local fork of X Layer testnet). ` +
      `The on-testnet deployment runs the moment the deployer wallet is funded from the official X Layer testnet faucet ` +
      `(0.2 OKB/day, address-only) — a single command in the project repo (<span class="mono">scripts/deploy-testnet.sh</span>) ` +
      `performs it and this panel will then read live attestation counts from testnet. No mainnet funds are involved at any point.`;
    return;
  }
  try {
    const n = await rpcRequest("eth_call", [{ to: REGISTRY_ADDRESS, data: SEL.attestationCount }, "latest"], [TESTNET_RPC]);
    el.innerHTML = `Registry live on X Layer testnet at <span class="mono">${REGISTRY_ADDRESS}</span> — attestations recorded so far: <b>${BigInt(n)}</b>.`;
  } catch (e) {
    el.innerHTML = `<span class="bad">Registry read failed: ${escapeHtml(e.message)}</span>`;
  }
}

$("refresh").addEventListener("click", refresh);
$("load-more").addEventListener("click", loadMore);
$("lk-go").addEventListener("click", circuitLookup);
$("vf-go").addEventListener("click", verifyAddress);
refresh();
registryStatus();
