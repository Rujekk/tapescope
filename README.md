# TapeScope — TapeOut Circuit Explorer & Verification Attestations

**The trust layer for TapeOut on X Layer.** TapeScope is a live circuit
explorer that reads TapeOut's processors, circuits, factory and market
directly from X Layer **mainnet** (read-only, in the visitor's browser), plus
a public attestation registry — our own contract on X Layer **testnet** —
where anyone who re-verifies a circuit's on-chain data anchors a signed,
timestamped verdict.

Built for the **OKX X Layer TapeOut Accelerate** hackathon. Event facts and
technical recon: [`EVENT-FACTS.md`](EVENT-FACTS.md), [`RECON.md`](RECON.md).

## Why it exists

TapeOut is growing fast — **466 processors** were registered in the factory
when we probed mainnet on 2026-12-01 (block 77,359,302) — but a buyer,
marketplace or DeWEB host has no neutral way to answer basic questions:
*Is this address really a TapeOut processor? Who created it? How many circuits
does it hold, who holds circuit #7, what are its fees — and has anyone
independently re-checked this circuit's data?* TapeScope answers the factual
half with live chain reads and the trust half with attestations.

## What works today

- **Live factory & market overview** — processor count, fees, owner, seal
  status and current EIP-1967 implementations, read at a pinned block.
- **Full processor browser** — all processors resolved from the factory by
  index: name, contract, circuit count, creator, transistor supply vs. cap,
  mint price, tape-out fee (detail view).
- **Circuit lookup** — processor # + circuit ID → current holder (`ownerOf`),
  with correct handling of TapeOut's 1-based circuit IDs.
- **Address verification** — any address checked against the factory's own
  `isCPU` registry: the first defense against look-alike contracts and
  name-collision tokens.
- **Attestation registry (contract)** — `TapeScopeRegistry`
  (`contracts/src/TapeScopeRegistry.sol`): permissionless attestations
  (processor, circuit ID, keccak256 data hash, verdict, attester, timestamp,
  evidence URI), revocable by the author, indexed per circuit and per
  attester. **10/10 Foundry tests pass**; the registry is **deployed on
  X Layer testnet (chainId 1952)** at
  `0x56e38555babf525eb1a65b9ffb4f8589d1d13335`, with the first attestation
  recorded on-chain (tx
  `0xaff0855ef9b971ec7230e8f79c9f50161d1f58452e143bb4e67ce577145ad1dd`) and
  read back verified — see “Deploy the registry” below.

## Honesty labels (also shown in the app)

- All explorer data = **TapeOut on X Layer mainnet (chain 196), read-only**
  via public RPC `eth_call`. TapeScope never writes to mainnet, never asks
  for a wallet, keys or signatures.
- The attestation registry = **our contract on X Layer testnet (chain 1952)**.
  It stores references and hashes only. An attestation records *that a named
  attester checked a circuit* — provenance, not a guarantee.
- Every number in the app comes from a live RPC read; the build-time probe is
  recorded in [`docs/LIVE-SNAPSHOT.md`](docs/LIVE-SNAPSHOT.md) and every
  selector's provenance in [`docs/ABI-NOTES.md`](docs/ABI-NOTES.md).

## Run the explorer locally

The frontend is dependency-free static HTML/JS — no build step:

```bash
cd frontend
python3 -m http.server 8080
# open http://localhost:8080
```

(or host `frontend/` on any static host — GitHub Pages, Netlify, IPFS.)

## Contracts: build & test

```bash
cd contracts
forge test        # 10/10 passing
forge build
```

## Deploy the registry (X Layer testnet, chainId 1952)

The deployer is a fresh burner wallet created for this project
(`0x30BB58e9C922BcC43833aDa2744F309c18b9Eb80`); its key lives outside this
repo in `~/workspace/okx-xlayer-tapeout-keys/` (mode 600) and is never
committed. One step needs a human in a browser:

1. Open https://www.okx.com/xlayer/faucet, select OKB on X Layer testnet,
   enter the burner address above, claim (0.2 OKB/day; deployment needs
   ~0.001).
2. Run `bash scripts/deploy-testnet.sh` — it verifies chain ID 1952, deploys,
   and prints the registry address + a live `attestationCount()` readback.
3. Put the address into `frontend/app.js` (`REGISTRY_ADDRESS`) — the
   attestation panel then reads live counts from testnet.

**Mainnet is never touched by any script in this repo.**

## Repository layout

```
frontend/    Static explorer app (index.html, app.js, logo.png)
contracts/   TapeScopeRegistry (Solidity + Foundry tests + deploy script)
scripts/     deploy-testnet.sh · probe_snapshot.py (live mainnet probe)
docs/        ABI-NOTES.md (selector provenance) · LIVE-SNAPSHOT.md (observed values)
SUBMISSION/  Hackathon submission package (README, pitch deck, demo script, form answers)
```

## License

MIT.
