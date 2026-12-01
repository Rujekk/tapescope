# TapeScope — Pitch Deck

*OKX X Layer TapeOut Accelerate · Solo builder · 10 slides*

---

## 1 — Problem

TapeOut is turning digital circuits into on-chain assets — processors,
circuit NFTs, a circuit market, DeWEB sites. But the ecosystem has **no
trust layer**:

- A buyer can't easily tell whether an address is a genuine TapeOut
  processor or a look-alike (name-collision tokens already exist).
- Nobody can see, in one place, a processor's creator, circuit count, fees,
  supply — or a specific circuit's current holder.
- Worst of all: **there is no record of who has independently re-checked a
  circuit's data.** Every trade is a leap of faith.

## 2 — Solution

**TapeScope**: the circuit explorer & verification-attestation layer for
TapeOut on X Layer.

- **Explore** — every processor and circuit, read live from mainnet.
- **Verify** — any address checked against the factory's own registry.
- **Attest** — verifiers anchor signed, timestamped verdicts about specific
  circuits in a public registry, building a track record the whole ecosystem
  can price trust on.

## 3 — Why TapeOut, why X Layer

- TapeOut is **mainnet-only on X Layer** and growing: **466 processors**
  registered at our live probe (Dec 1, 2026, block 77,359,302) — up from the
  461 public crawls showed the same day.
- X Layer's cheap, fast finality makes per-circuit reads and attestations
  economically trivial.
- The event FAQ explicitly blesses this shape: build on TapeOut's contracts
  and on-chain data; interfaces need not be on-chain.

## 4 — Product tour

- **Factory & market overview**: counts, fees, owner, seal status, current
  proxy implementations — the “can the rules change?” panel.
- **Processor browser**: all 466 processors, paginated, with creator,
  circuit count, transistor minted/cap, mint price; click for full detail.
- **Circuit lookup**: processor # + circuit ID → current holder.
- **Address verification**: `isCPU` check straight from the factory.
- **Attestation panel**: the registry, its rules, and its live status.

## 5 — How it works

```
Browser ──eth_call──► X Layer mainnet RPC (public)
                      ├─ Factory 0x1f09…760761 → cpuAt(i) → processor contracts
                      ├─ Processor contracts → name, nextId, TAPEOUT_FEE,
                      │    transistors → creator, minted, cap, mintPrice
                      ├─ Circuits → ownerOf(circuitId)
                      └─ Market 0xd89f…75DB → feeBps, nextListingId, owner
Verifier ──tx──► TapeScopeRegistry (X Layer testnet 1952)
                      └─ attest(processor, circuitId, keccak256(data), verdict)
```

- Zero backend, zero API keys, zero wallet for readers.
- Every selector documented and live-verified (`docs/ABI-NOTES.md`).

## 6 — Trust model

- The explorer shows **only what the chain returns**, pinned to a stated
  block. If a read fails, TapeScope shows less — never an estimate.
- Attestations record **claims with provenance** (who, when, which hash,
  which verdict, evidence link), revocable by their author. Truth emerges
  from track records — the same way code-review signatures and audit
  reputations work everywhere else.
- Labels are explicit everywhere: mainnet data is TapeOut's; the registry is
  ours, on testnet.

## 7 — Users & how we reach them

- **Circuit buyers / collectors** — due diligence before a purchase.
- **Processor creators** — a canonical, linkable profile of their work.
- **Marketplaces & DeWEB hosts** — embed verification before listing/hosting.
- **Auditors & researchers** — a public venue to publish circuit checks.
- Reach: link from market listings and creator pages, TapeOut community
  channels, and the explorer being the default answer to “is this legit?”.

## 8 — Business model

- **Pro API / bulk feeds** for marketplaces and integrators (attestation
  lookups, processor webhooks on proxy upgrades) — subscription in OKB/USDT.
- **Verification campaigns**: creators pay per attestation round when
  launching a processor (attesters compete; TapeScope takes a protocol fee).
- **Verified-creator pages & trust badges** for DeWEB hosts.
- Explorer itself stays free and read-only — it's the funnel.

## 9 — Retention

- Attestations accumulate as **non-transferable reputation**: the longer a
  creator/verifier builds history in TapeScope, the costlier it is to leave.
- Upgrade-watch alerts (factory/market are unsealed proxies today) bring
  users back on every implementation change.
- New processors appear daily; the explorer is the habit-forming front page.

## 10 — Status & roadmap

**Now (event window):** live mainnet explorer (factory, market, all
processors, circuit lookup, address verification); registry contract with
10/10 Foundry tests, **deployed on X Layer testnet**
(`0x56e38555babf525eb1a65b9ffb4f8589d1d13335`) with the first attestation
already recorded on-chain and verified by read-back.

**Next:** open public attestations → watch/alert
service → mainnet registry once attestation demand is proven → Pro API.

**Ask:** TapeOut Accelerate prize + introductions to the TapeOut team and
marketplace integrators, so TapeScope becomes the ecosystem's default
verification front-end.
