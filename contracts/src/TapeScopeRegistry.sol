// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title TapeScopeRegistry
/// @notice Permissionless attestation registry for TapeOut circuit verification.
/// @dev TapeScope is a circuit explorer & verification tool for the TapeOut
///      protocol. TapeOut itself lives on X Layer MAINNET (chainId 196) and is
///      read-only for us. This registry is OUR contract, deployed on X Layer
///      TESTNET (chainId 1952). An attestation records: which mainnet TapeOut
///      processor contract + circuit ID was checked, the keccak256 hash of the
///      circuit data (netlist) the attester verified, who attested, when, and
///      their verdict. The registry records claims with provenance — it does
///      not (and cannot) assert that a claim is true; readers weigh the
///      attester's track record, exactly like a code-review signature log.
contract TapeScopeRegistry {
    /// @notice Verified = attester recomputed/checked the circuit data and the
    ///         hash matches what is on TapeOut mainnet.
    ///         Flagged = attester found a mismatch or a concern.
    ///         Informational = a note about the circuit, no pass/fail claim.
    enum Verdict {
        Verified,
        Flagged,
        Informational
    }

    struct Attestation {
        address processor; // TapeOut processor (circuit NFT) contract, X Layer mainnet
        uint256 circuitId; // circuit token ID inside the processor (TapeOut IDs start at 1)
        bytes32 dataHash; // keccak256 of the circuit data / netlist that was verified
        Verdict verdict;
        address attester;
        uint64 timestamp;
        string evidenceURI; // optional link to a verification report (may be empty)
        bool revoked;
    }

    Attestation[] public attestations;

    mapping(address => mapping(uint256 => uint256[])) private _byCircuit;
    mapping(address => uint256[]) private _byAttester;

    event Attested(
        uint256 indexed id,
        address indexed processor,
        uint256 indexed circuitId,
        address attester,
        Verdict verdict,
        bytes32 dataHash
    );
    event Revoked(uint256 indexed id, address indexed attester);

    error ZeroProcessor();
    error ZeroDataHash();
    error BadId();
    error NotAttester();
    error AlreadyRevoked();

    /// @notice Record an attestation for a TapeOut circuit.
    /// @param processor  TapeOut processor contract address (X Layer mainnet).
    /// @param circuitId  Circuit token ID inside that processor.
    /// @param dataHash   keccak256 of the circuit data/netlist verified.
    /// @param verdict    The attester's verdict.
    /// @param evidenceURI Optional link to supporting evidence (may be empty).
    /// @return id The attestation ID.
    function attest(
        address processor,
        uint256 circuitId,
        bytes32 dataHash,
        Verdict verdict,
        string calldata evidenceURI
    ) external returns (uint256 id) {
        if (processor == address(0)) revert ZeroProcessor();
        if (dataHash == bytes32(0)) revert ZeroDataHash();

        id = attestations.length;
        attestations.push(
            Attestation({
                processor: processor,
                circuitId: circuitId,
                dataHash: dataHash,
                verdict: verdict,
                attester: msg.sender,
                timestamp: uint64(block.timestamp),
                evidenceURI: evidenceURI,
                revoked: false
            })
        );
        _byCircuit[processor][circuitId].push(id);
        _byAttester[msg.sender].push(id);

        emit Attested(id, processor, circuitId, msg.sender, verdict, dataHash);
    }

    /// @notice Revoke one of your own attestations (e.g. after finding an error).
    ///         Revoked attestations stay visible with revoked = true; history
    ///         is never deleted.
    function revoke(uint256 id) external {
        if (id >= attestations.length) revert BadId();
        Attestation storage a = attestations[id];
        if (a.attester != msg.sender) revert NotAttester();
        if (a.revoked) revert AlreadyRevoked();
        a.revoked = true;
        emit Revoked(id, msg.sender);
    }

    /// @notice Total number of attestations ever recorded.
    function attestationCount() external view returns (uint256) {
        return attestations.length;
    }

    /// @notice Read one attestation in full.
    function getAttestation(uint256 id) external view returns (Attestation memory) {
        if (id >= attestations.length) revert BadId();
        return attestations[id];
    }

    /// @notice All attestation IDs recorded for one circuit, oldest first.
    function circuitAttestations(address processor, uint256 circuitId)
        external
        view
        returns (uint256[] memory)
    {
        return _byCircuit[processor][circuitId];
    }

    /// @notice All attestation IDs recorded by one attester, oldest first.
    function attesterAttestations(address attester) external view returns (uint256[] memory) {
        return _byAttester[attester];
    }
}
