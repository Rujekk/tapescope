# Submission Form Answers — OKX X Layer TapeOut Accelerate

Form: https://forms.gle/EoDNbxQ65dev1wFd9
(“OKX X Layer TapeOut Accelerate: Tapeout Registration” — deadline Dec 7, 2026, 11:59 PM UTC.
Submitting requires a signed-in Google account. Each block below is paste-ready for one field.)

---

**Full Name** *
```
Jamaludin
```

**Nationality** *
```
Indonesia
```

**Project name** *
```
TapeScope
```

**Logo upload (256×256, ≤10 MB)** *
```
Upload: SUBMISSION/logo.png (256×256 PNG, 15 KB)
```

**Telegram handle** *
```
@ForbinN
```

**Project X Account** *
```
@Rujekkkk (https://x.com/Rujekkkk)
```
*(Decision reserved for the user — personal @Rujekkkk vs. a new project account. Do not submit until he chooses.)*

**Team contact email** *
```
syngnaniii@gmail.com
```

**Team size (max 4)** *
```
1
```

**Team background** *
```
Solo builder (Jamaludin, Indonesia) focused on on-chain tooling and smart-contract security. Recent shipped builds (Nov–Dec 2026): AgentOdds, a binary prediction-market program on Solana devnet; AgentVault HSK, an ERC-4626 vault with EIP-712 session grants (HashKey Chain testnet); AgentSpend Rail, an x402-paying agent with an ERC-8004 identity on Celo mainnet; AgentBounty, a reactive-contract bounty protocol (Reactive Network). Plus static-audit bug-bounty work across EVM protocols. TapeScope was researched, built and tested solo during the event window: live mainnet data integration, a dependency-free static frontend, and a Foundry-tested attestation registry.
```

**Elevator pitch** *
```
TapeScope is the trust layer for TapeOut on X Layer: a live circuit explorer that reads every processor and circuit straight from mainnet — factory, market, creators, supplies, fees, circuit holders — plus a public attestation registry where anyone who re-verifies a circuit's on-chain data anchors a signed, timestamped verdict. Buyers verify before they buy, honest creators build a public track record, and marketplaces and DeWEB hosts can price trust on evidence instead of claims. No wallet needed to read; every number comes from a live eth_call.
```

**GitHub repo link** *
```
[PLACEHOLDER — insert the public GitHub repo URL once the TapeScope repo is published]
```

**Demo video link (max 3 min)** *
```
[PLACEHOLDER — insert the video URL after recording with SUBMISSION/DEMO_SCRIPT.md]
```

**Project website** (optional)
```
[OPTIONAL — insert the static hosting URL (e.g. GitHub Pages) once frontend/ is deployed; the app is a dependency-free static site]
```

---

## Supporting facts for the description fields (verified live, 2026-12-01)

- TapeOut factory (X Layer mainnet): `0x1f09daefa827f02cbb40967cc91b259763760761` — 466 processors at block 77,359,302.
- TapeOut circuit market (X Layer mainnet): `0xd89f358c48a7B632c9845af2a02A32eB90DD75DB` — fee 100 bps, next listing ID 4.
- TapeScope uses TapeOut **on-chain data on X Layer** via public-RPC `eth_call` (factory `cpuCount`/`cpuAt`/`isCPU`, per-processor `name`/`nextId`/`TAPEOUT_FEE`/`transistors`, transistor `creator`/`minted`/`supplyCap`/`mintPrice`, circuit `ownerOf`, market `feeBps`/`nextListingId`) — the integration route the event FAQ sanctions for apps/tools.
- TapeScopeRegistry (our contract): X Layer **testnet** (chainId 1952) — built, 10/10 Foundry tests passing, deployment pipeline proven on a local testnet fork; on-testnet deployment is staged on the official faucet claim (documented in the repo README). Registry address: `[insert after deploy]`.
- No entry fee, no mainnet spend, no wallet connection was needed to build or run TapeScope's explorer.
