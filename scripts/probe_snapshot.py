#!/usr/bin/env python3
"""Live probe of TapeOut contracts on X Layer mainnet (read-only eth_call)."""
import json, urllib.request

RPC = "https://rpc.xlayer.tech"
FACTORY = "0x1f09daefa827f02cbb40967cc91b259763760761"
MARKET = "0xd89f358c48a7B632c9845af2a02A32eB90DD75DB"
IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"

_id = [0]
def rpc(method, params):
    _id[0] += 1
    body = json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": method, "params": params}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.load(r)
    if "error" in j:
        raise RuntimeError(j["error"].get("message", str(j["error"])))
    return j["result"]

def call(to, data, block="latest"):
    return rpc("eth_call", [{"to": to, "data": data}, block])

def u256arg(n):
    return format(n, "064x")

def as_uint(w): return int(w, 16)
def as_addr(w): return "0x" + w[-40:]
def as_bool(w): return int(w, 16) != 0
def as_string(raw):
    b = bytes.fromhex(raw[2:])
    off = int.from_bytes(b[0:32], "big")
    ln = int.from_bytes(b[off:off+32], "big")
    return b[off+32:off+32+ln].decode("utf-8", "replace")

SEL = {
    "cpuCount": "0xa94da8a7", "deployFee": "0xeb2a5d2c", "protocolFee": "0xb0e21e8a",
    "isSealed": "0x631f9852", "owner": "0x8da5cb5b", "cpuAt": "0x4bc7cbbd",
    "transistorBeacon": "0xb3746a25", "circuitBeacon": "0xddcb22fa",
    "lensTapeoutFee": "0xadfb2b69", "stdTapeoutFee": "0xe01ddd10",
    "nextId": "0x61b8ce8c", "supplyCap": "0x8f770ad0", "minted": "0x4f02c420",
    "mintPrice": "0x6817c76c", "feeBps": "0x24a9d853", "nextListingId": "0xaaccf1ec",
    "transistors": "0x6fbd1719", "creator": "0x02d05d3f",
    "name": "0x06fdde03", "symbol": "0x95d89b41", "totalSupply": "0x18160ddd",
    "ownerOf": "0x6352211e",
}

def try_read(label, to, data, dec):
    try:
        out = call(to, data)
        print(f"  {label}: {dec(out)}")
        return out
    except Exception as e:
        print(f"  {label}: FAILED ({e})")
        return None

block = rpc("eth_blockNumber", [])
print(f"block: {int(block,16)} ({block})")

print("== FACTORY ==")
cnt = try_read("cpuCount", FACTORY, SEL["cpuCount"], as_uint)
try_read("deployFee", FACTORY, SEL["deployFee"], as_uint)
try_read("protocolFee", FACTORY, SEL["protocolFee"], as_uint)
try_read("isSealed", FACTORY, SEL["isSealed"], as_bool)
try_read("owner", FACTORY, SEL["owner"], as_addr)
try_read("transistorBeacon", FACTORY, SEL["transistorBeacon"], as_addr)
try_read("circuitBeacon", FACTORY, SEL["circuitBeacon"], as_addr)
impl = rpc("eth_getStorageAt", [FACTORY, IMPL_SLOT, "latest"])
print(f"  implementation (EIP-1967): {as_addr(impl)}")

print("== MARKET ==")
try_read("feeBps", MARKET, SEL["feeBps"], as_uint)
try_read("nextListingId", MARKET, SEL["nextListingId"], as_uint)
try_read("isSealed", MARKET, SEL["isSealed"], as_bool)
try_read("owner", MARKET, SEL["owner"], as_addr)
impl = rpc("eth_getStorageAt", [MARKET, IMPL_SLOT, "latest"])
print(f"  implementation (EIP-1967): {as_addr(impl)}")

count = as_uint(cnt) if cnt else 0
indices = sorted(set([0, 1, 2, count - 1])) if count else []
procs = {}
for i in indices:
    print(f"== PROCESSOR #{i} ==")
    raw = try_read(f"cpuAt({i})", FACTORY, SEL["cpuAt"] + u256arg(i), as_addr)
    if not raw: continue
    p = as_addr(raw)
    procs[i] = p
    try_read("name", p, SEL["name"], as_string)
    nxt = try_read("nextId", p, SEL["nextId"], as_uint)
    try_read("tapeoutFee [lens sel 0xadfb2b69]", p, SEL["lensTapeoutFee"], as_uint)
    try_read("tapeoutFee [std sel 0xe01ddd10]", p, SEL["stdTapeoutFee"], as_uint)
    traw = try_read("transistors", p, SEL["transistors"], as_addr)
    # circuit lookup probes: ownerOf for first/last circuit id
    if nxt:
        n = as_uint(nxt)
        for cid in sorted(set([0, 1, n - 1])):
            if 0 <= cid < n:
                try_read(f"ownerOf({cid})", p, SEL["ownerOf"] + u256arg(cid), as_addr)
    if traw:
        t = as_addr(traw)
        print(f"  -- transistor token {t} --")
        try_read("name", t, SEL["name"], as_string)
        try_read("symbol", t, SEL["symbol"], as_string)
        try_read("mintPrice", t, SEL["mintPrice"], as_uint)
        try_read("minted", t, SEL["minted"], as_uint)
        try_read("supplyCap", t, SEL["supplyCap"], as_uint)
        try_read("totalSupply", t, SEL["totalSupply"], as_uint)
        try_read("protocolFee", t, SEL["protocolFee"], as_uint)
        try_read("creator", t, SEL["creator"], as_addr)
print("processors:", json.dumps(procs))
