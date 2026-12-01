// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {TapeScopeRegistry} from "../src/TapeScopeRegistry.sol";

/// @dev Minimal cheatcode interface (self-contained; no forge-std dependency).
interface CheatCodes {
    function prank(address msgSender) external;
    function warp(uint256 newTimestamp) external;
    function expectEmit(bool checkTopic1, bool checkTopic2, bool checkTopic3, bool checkData) external;
}

/// @dev Minimal assertion helpers (self-contained).
abstract contract MiniTest {
    CheatCodes internal constant vm = CheatCodes(0x7109709ECfa91a80626fF3989D68f67F5b1DD12D);

    function fail(string memory what) internal pure {
        revert(string.concat("ASSERT FAILED: ", what));
    }

    function assertTrue(bool cond, string memory what) internal pure {
        if (!cond) fail(what);
    }

    function assertEq(uint256 a, uint256 b, string memory what) internal pure {
        if (a != b) fail(what);
    }

    function assertEq(address a, address b, string memory what) internal pure {
        if (a != b) fail(what);
    }

    function assertEq(bytes32 a, bytes32 b, string memory what) internal pure {
        if (a != b) fail(what);
    }

    function assertEq(string memory a, string memory b, string memory what) internal pure {
        if (keccak256(bytes(a)) != keccak256(bytes(b))) fail(what);
    }
}

contract TapeScopeRegistryTest is MiniTest {
    TapeScopeRegistry internal reg;

    address internal constant PROC0 = 0x839bdD6fa7A66416A609A735e11DE5411B98574e; // real TapeOut processor #0, X Layer mainnet
    address internal constant ALICE = address(0xA11CE);
    address internal constant BOB = address(0xB0B);

    bytes32 internal constant HASH1 = keccak256("netlist-circuit-7");
    bytes32 internal constant HASH2 = keccak256("netlist-circuit-8");

    event Attested(
        uint256 indexed id,
        address indexed processor,
        uint256 indexed circuitId,
        address attester,
        TapeScopeRegistry.Verdict verdict,
        bytes32 dataHash
    );
    event Revoked(uint256 indexed id, address indexed attester);

    function setUp() public {
        reg = new TapeScopeRegistry();
    }

    function test_attest_storesAllFields() public {
        vm.warp(1_700_000_000);
        uint256 id = reg.attest(PROC0, 7, HASH1, TapeScopeRegistry.Verdict.Verified, "https://example.org/report/7");
        assertEq(id, 0, "first id is 0");
        assertEq(reg.attestationCount(), 1, "count is 1");

        TapeScopeRegistry.Attestation memory a = reg.getAttestation(0);
        assertEq(a.processor, PROC0, "processor stored");
        assertEq(a.circuitId, 7, "circuitId stored");
        assertEq(a.dataHash, HASH1, "dataHash stored");
        assertTrue(a.verdict == TapeScopeRegistry.Verdict.Verified, "verdict stored");
        assertEq(a.attester, address(this), "attester is caller");
        assertEq(uint256(a.timestamp), 1_700_000_000, "timestamp stored");
        assertEq(a.evidenceURI, "https://example.org/report/7", "evidence URI stored");
        assertTrue(!a.revoked, "not revoked");
    }

    function test_attest_emitsEvent() public {
        vm.expectEmit(true, true, true, true);
        emit Attested(0, PROC0, 7, address(this), TapeScopeRegistry.Verdict.Verified, HASH1);
        reg.attest(PROC0, 7, HASH1, TapeScopeRegistry.Verdict.Verified, "");
    }

    function test_attest_multipleAndIndexes() public {
        reg.attest(PROC0, 7, HASH1, TapeScopeRegistry.Verdict.Verified, "");
        vm.prank(ALICE);
        reg.attest(PROC0, 7, HASH2, TapeScopeRegistry.Verdict.Flagged, "ipfs://evidence");
        vm.prank(BOB);
        reg.attest(PROC0, 8, HASH2, TapeScopeRegistry.Verdict.Informational, "");

        assertEq(reg.attestationCount(), 3, "count is 3");

        uint256[] memory forCircuit7 = reg.circuitAttestations(PROC0, 7);
        assertEq(forCircuit7.length, 2, "two attestations for circuit 7");
        assertEq(forCircuit7[0], 0, "oldest first [0]");
        assertEq(forCircuit7[1], 1, "oldest first [1]");

        uint256[] memory forCircuit8 = reg.circuitAttestations(PROC0, 8);
        assertEq(forCircuit8.length, 1, "one attestation for circuit 8");

        uint256[] memory byAlice = reg.attesterAttestations(ALICE);
        assertEq(byAlice.length, 1, "alice has one");
        assertEq(byAlice[0], 1, "alice's id");

        TapeScopeRegistry.Attestation memory flagged = reg.getAttestation(1);
        assertTrue(flagged.verdict == TapeScopeRegistry.Verdict.Flagged, "flagged verdict");
        assertEq(flagged.attester, ALICE, "flagged attester");
    }

    function test_attest_rejectsZeroProcessor() public {
        try reg.attest(address(0), 7, HASH1, TapeScopeRegistry.Verdict.Verified, "") {
            fail("zero processor must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.ZeroProcessor.selector, "ZeroProcessor error");
        }
        assertEq(reg.attestationCount(), 0, "nothing stored");
    }

    function test_attest_rejectsZeroHash() public {
        try reg.attest(PROC0, 7, bytes32(0), TapeScopeRegistry.Verdict.Verified, "") {
            fail("zero hash must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.ZeroDataHash.selector, "ZeroDataHash error");
        }
    }

    function test_revoke_onlyByAttester() public {
        reg.attest(PROC0, 7, HASH1, TapeScopeRegistry.Verdict.Verified, "");

        vm.prank(BOB);
        try reg.revoke(0) {
            fail("non-attester revoke must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.NotAttester.selector, "NotAttester error");
        }

        vm.expectEmit(true, true, false, false);
        emit Revoked(0, address(this));
        reg.revoke(0);

        TapeScopeRegistry.Attestation memory a = reg.getAttestation(0);
        assertTrue(a.revoked, "revoked flag set");
        assertEq(reg.attestationCount(), 1, "history preserved after revoke");
    }

    function test_revoke_twiceReverts() public {
        reg.attest(PROC0, 7, HASH1, TapeScopeRegistry.Verdict.Verified, "");
        reg.revoke(0);
        try reg.revoke(0) {
            fail("second revoke must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.AlreadyRevoked.selector, "AlreadyRevoked error");
        }
    }

    function test_getAttestation_badIdReverts() public {
        try reg.getAttestation(42) returns (TapeScopeRegistry.Attestation memory) {
            fail("bad id must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.BadId.selector, "BadId error");
        }
    }

    function test_revoke_badIdReverts() public {
        try reg.revoke(9) {
            fail("bad id revoke must revert");
        } catch (bytes memory reason) {
            assertEq(bytes4(reason), TapeScopeRegistry.BadId.selector, "BadId error");
        }
    }

    function test_emptyIndexes() public view {
        assertEq(reg.circuitAttestations(PROC0, 999).length, 0, "no attestations yet");
        assertEq(reg.attesterAttestations(BOB).length, 0, "bob has none");
        assertEq(reg.attestationCount(), 0, "count zero");
    }
}
