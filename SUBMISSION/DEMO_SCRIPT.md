# TapeScope — Demo Video Script (target 2:45, hard cap 3:00)

Format: screen recording of the live app (host `frontend/` locally or on any
static host) + voiceover. Everything shown is a live mainnet read — record in
one take against the real RPC; the block number on screen will differ from
the script, which is the point.

---

**0:00–0:20 — The problem**
> VO: “TapeOut lets anyone tape out digital circuits as on-chain assets on
> X Layer. There are already hundreds of processors — but no neutral way to
> check what a processor or circuit really is, and no record of who has
> verified one. That's the gap TapeScope fills.”
> SCREEN: TapeScope header; scroll the honesty badges (“mainnet read-only /
> registry on testnet / no wallet”).

**0:20–0:50 — Live ecosystem overview**
> VO: “Everything on this page is a live read from TapeOut's own contracts.
> The factory reports 466 registered processors” *(say the number on your
> screen)* “— and TapeScope pins every read to the block shown here, so the
> page is one consistent snapshot.”
> SCREEN: stats row; factory card (fees, owner, *not sealed*, implementation);
> market card (1% fee, next listing ID).

**0:50–1:25 — Processor browser**
> VO: “Every processor is its own contract, resolved from the factory by
> index. Here's each one's name, circuit count, creator, and how many of its
> transistors are minted against the cap.”
> SCREEN: load more processors; click processor #2 “Xehemoth” → detail panel
> (26 circuits, mint price, tape-out fee, OKLink links).

**1:25–1:55 — Circuit lookup + address verification**
> VO: “Circuits are NFTs inside the processor. Look up circuit 1 of
> processor 0 and you get its current holder, straight from `ownerOf`.
> And any address can be checked against the factory's own registry —”
> SCREEN: run the lookup; then paste the *market* address into “Verify a
> processor address” → “Not a TapeOut processor” — the anti-scam check.

**1:55–2:30 — Attestations**
> VO: “Facts are half the problem; trust is the other half. Anyone who
> re-checks a circuit's data can anchor an attestation — processor, circuit
> ID, the keccak hash of what they verified, and a verdict — in the
> TapeScopeRegistry. It's permanent, attributable, and revocable only by its
> author, so reputations compound in public.”
> SCREEN: attestation panel; cut to the contract + `forge test` output
> (10/10 passing); show the registry's live testnet status (deployed at
> `0x56e38555babf525eb1a65b9ffb4f8589d1d13335`, first attestation on-chain).

**2:30–2:45 — Close**
> VO: “TapeScope: explore every TapeOut circuit, verify before you trust,
> and let verification itself become on-chain reputation. Built solo for
> TapeOut Accelerate — links in the submission.”
> SCREEN: logo + repo/submission links.

---

Recording checklist:
- [ ] Browser zoom ~110% so table text is legible at 1080p.
- [ ] Fresh page load on camera (the “Live — chain 196” status must appear).
- [ ] No wallet popups anywhere (there are none by design — say so if asked).
- [ ] Total runtime ≤ 3:00 (form requirement).
