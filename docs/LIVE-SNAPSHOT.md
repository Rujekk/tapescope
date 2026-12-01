# Live mainnet snapshot — values actually read while building TapeScope

Read-only `eth_call` probe against `https://rpc.xlayer.tech` (X Layer mainnet,
chainId 196), **2026-12-01 ≈12:33 UTC, pinned at block 77,359,302**.
Reproduce any time with `python3 scripts/probe_snapshot.py`.
These are the same reads the frontend performs in the visitor's browser.

## Factory — 0x1f09daefa827f02cbb40967cc91b259763760761

| Field | Value |
|---|---|
| Processors (`cpuCount`) | **466** |
| Deploy fee (`deployFee`) | 10000000 (raw on-chain value) |
| Protocol fee (`protocolFee`) | 1000000 (raw on-chain value) |
| Sealed (`isSealed`) | false |
| Owner | 0xb3d85b42a045c1a88d800cad0f55d2566a4d3138 |
| Transistor beacon | 0x1059ad62cabb6a6925bb65aa617300556c60a51b |
| Circuit beacon | 0xf70d1ed4f62cf3780157b0b421b7e2f45bd0991c |
| Implementation (EIP-1967) | 0x336e9f0f4c3fee7c8c803377e4dea00293f4ae2a |
| `isCPU(processor #0)` / `isCPU(market)` | true / false |

## Circuit market — 0xd89f358c48a7B632c9845af2a02A32eB90DD75DB

| Field | Value |
|---|---|
| Fee (`feeBps`) | 100 bps = 1% |
| Next listing ID | 4 |
| Sealed | false |
| Owner | 0xb3d85b42a045c1a88d800cad0f55d2566a4d3138 |
| Implementation (EIP-1967) | 0x38d688f4793a9bf270c2c99492c9a1e45163db6e |

## Sampled processors

| # | Name | Processor contract | Circuits (nextId − 1) | Tape-out fee | Transistor contract | Minted / cap | Mint price | Creator |
|---|---|---|---|---|---|---|---|---|
| 0 | OnlyTestXLayer | 0x839bdd6fa7a66416a609a735e11de5411b98574e | 105 | 0.0013 | 0xbe0eee424c49d44592e4d498740f5b031ef8e26d | 100000 / 100000 | 0 | 0x571d447f4f24688ec35ccf07f1d6993655f6af15 |
| 1 | My4004 | 0x0565ea48ca41ae559d8d491dbb0a9ec945db551b | 99 | 0.0013 | 0x3246190603a426ad4f3ca91da28c4ba4681e26be | 100000 / 100000 | 0.00066 | 0x7f9912aaf894017116f35edb5f0c21d5fffdf726 |
| 2 | Xehemoth | 0xe0ef4fffd869cbd24b2f83e6d2d83109937e05ff | 26 | 0.0013 | 0xe9a171b6cb5bce21a9e433a255533d33d82e977f | 183 / 100000 | 0.01 | 0x5e9be88d213c505913fb3110916363d93eb00047 |
| 465 | Chess Arena | 0x35c6ecb626f32663ad3b11d4312cec17e6b854a6 | 0 | 0.0013 | 0x210b076ed1e6c26bb685676198deff99b3a0e0a9 | 4130 / 100000 | 0 | 0x50791b72b45a858d78f5155b934985d37394a113 |

Notes from the probe:
- Circuit IDs are **1-based**: `ownerOf(0)` reverts on every sampled processor;
  `ownerOf(1)` and `ownerOf(nextId − 1)` return holders.
- Fee/price values above are shown in 18-decimal on-chain units (raw values in
  `docs/ABI-NOTES.md` / probe output). Factory `deployFee`/`protocolFee` are
  recorded raw — their stored magnitudes do not match the 18-decimal pattern,
  so TapeScope does not assert a denomination for them.
- tapeout.work's public page showed 461 processors when crawled earlier the
  same day; the live chain read (466) is the source of truth and is what the
  frontend displays.

## Testnet (chainId 1952) — registry status at build time

- Testnet chain ID verified via RPC: **1952** (the legacy 195 is obsolete).
- TapeScopeRegistry: **not yet deployed on the real testnet** — deployer
  (burner) wallet `0x30BB58e9C922BcC43833aDa2744F309c18b9Eb80` created fresh
  for this project, balance 0 testnet OKB at build time; the official faucet
  claim is a web-UI step (see README “Deploy the registry”).
- Deployment pipeline **proven end-to-end on a local fork of the testnet**:
  registry deployed at fork address 0x56e38555babF525eb1A65b9ffB4f8589D1D13335,
  a sample `attest()` transaction succeeded, `attestationCount()` returned 1,
  and `getAttestation(0)` / `circuitAttestations(...)` read back correctly.
  (Fork-only artifacts; they do not exist on the real testnet.)
