---
title: "HQC and Cryptographic Agility"
date: "2026-11-30"
tags: ["cryptography", "mathematics", "post-quantum", "history"]
excerpt: "Hamming Quasi-Cyclic, a key-encapsulation mechanism based on decoding random quasi-cyclic codes, gives our library an alternative to its lattice-based KEMs. A memory of Dick Hamming, the mathematics of HQC, and our implementation."
---

![Richard Hamming seated in his office, wearing his red tartan blazer.](/posts/images/hamming-tartan.jpg "Richard Hamming in his tartan blazer at the Naval Postgraduate School.")

When I finished my PhD in 1988, I interviewed at the Naval Postgraduate School and was offered a position. Dick Hamming told me that if I accepted, he would teach me how to be a great scientist. I asked whether he would still mentor me if I went elsewhere. He said no.

I miss him. He liked to joke that he and David Huffman, also a friend of mine, were opposites: Huffman removed redundancy, while Hamming added it.

Our [cryptography library](https://github.com/darrelllong/cryptography) now implements **Hamming Quasi-Cyclic (HQC)**, the code-based key-encapsulation mechanism (KEM) I said we needed in [the UOV post, *Oil and Vinegar*](/blog/2026-11-30-oil-and-vinegar/). UOV gave us an alternative for signatures. HQC gives us one for establishing a shared secret.

## Why a code-based KEM

The oil-and-vinegar post makes the case for cryptographic agility. We use an algorithm because we believe breaking it is computationally infeasible, and a new attack can show that belief to be wrong. A system must then be able to replace the algorithm. That requires formats that name the algorithm and parameter set, room for different key and ciphertext lengths, a tested way to distribute new keys and retire old ones, and an authenticated choice of algorithm so that an attacker cannot force a downgrade. NIST's [*Considerations for Achieving Crypto Agility*](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final) covers these requirements across protocols, applications, libraries, and infrastructure.

Miklós Ajtai, a friend from my IBM days and the reason my Erdős number is two, was one of the inventors of lattice-based cryptography. I remember sitting in the cafeteria at Almaden with Mikki, trying to understand his new idea for lattice cryptography. Ronald Fagin filled in details as I, an engineer at heart, asked questions. Mikki and Cynthia Dwork gave an early construction in their [1997 paper, *A Public-Key Cryptosystem with Worst-Case/Average-Case Equivalence*](https://research.ibm.com/publications/public-key-cryptosystem-with-worst-caseaverage-case-equivalence).

A replacement helps only if it rests on a different problem. The library's two KEMs, ML-KEM and NTRU, are both lattice-based, so an advance against lattice problems could affect both. UOV is a signature scheme and cannot establish a shared secret. HQC's security rests on decoding random quasi-cyclic codes, a problem from coding theory.

## Hamming distance and decoding

Hamming's 1950 paper, [*Error Detecting and Error Correcting Codes*](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x), shows how redundant bits let a receiver detect and correct errors. The **Hamming weight** of a binary vector is its number of ones; the **Hamming distance** between two vectors is the number of positions in which they differ. For example, `101001` and `100111` are distance three apart: their XOR, `001110`, has weight three.

An error-correcting code places its codewords far enough apart that a receiver can recover a codeword after some of its bits change. HQC measures errors in the Hamming metric, but its message code is not one of Hamming's codes. It concatenates a Reed–Solomon code with a duplicated Reed–Muller code, as the [HQC-RMRS paper](https://arxiv.org/abs/2005.10741) describes: the inner Reed–Muller decoder recovers bytes from noisy binary blocks, and the outer Reed–Solomon decoder corrects the errors that remain among those bytes.

This code and its decoder are public. HQC's security rests on a different problem, decoding random quasi-cyclic codes with errors of small Hamming weight, which is the basis of the [original HQC framework](https://arxiv.org/abs/1612.05572). The receiver uses a secret to remove a mask, exposing a word that the public decoder can correct.

## HQC and Classic McEliece

Another code-based KEM, **Classic McEliece**, uses binary Goppa codes. Its public key describes the code, while the private key retains the algebraic structure needed for efficient decoding. Classic McEliece uses the Niederreiter formulation, in which the ciphertext contains a syndrome of a random error vector. The receiver's secret Goppa structure lets it recover that vector. HQC instead uses a public Reed–Solomon/Reed–Muller decoder after its sparse secret removes a mask. Both systems rely on hard decoding problems, but the secret plays a different role. See the [Classic McEliece specification](https://classic.mceliece.org/mceliece-spec-20221023.pdf).

The size tradeoff is substantial. At target NIST category 1, `mceliece348864` has a 261,120-byte public key and a 96-byte ciphertext; HQC-1 v5.1 has a 2,241-byte public key and a 4,433-byte ciphertext. Classic McEliece's large public key can be worthwhile when it is distributed once and used for many encapsulations, amortizing that cost over its small ciphertexts. [NIST's fourth-round report](https://csrc.nist.gov/pubs/ir/8545/final) discusses this tradeoff.

## How the cancellation works

The arithmetic takes place in the ring

$$
R=\mathbb{F}_2[X]/(X^n-1).
$$

Coefficients are bits, addition is XOR, and multiplication wraps exponents around modulo $n.$ A vector and its cyclic shifts form a circulant matrix, so a polynomial product in $R$ stands for a product with an $n\times n$ binary matrix.

Let $h$ be a public random element of $R.$ The private vectors $x$ and $y$ are sparse: each has a prescribed small Hamming weight. The public key gives $h$ by a seed and includes

$$
s=x+hy.
$$

To encrypt a message $m,$ choose fresh sparse vectors $r_1,$ $r_2,$ and $e.$ Write $C(m)$ for its encoding in the public code and $T$ for truncation to the codeword's length. The ciphertext is

$$
u=r_1+hr_2,
\qquad
v=C(m)+T(sr_2+e).
$$

The receiver knows $y$ and computes

$$
\begin{aligned}
v+T(uy)
&=C(m)+T\bigl((x+hy)r_2+e+(r_1+hr_2)y\bigr)\\
&=C(m)+T(xr_2+r_1y+e).
\end{aligned}
$$

The two copies of $hyr_2$ cancel because addition is XOR. What remains is the codeword $C(m)$ plus an error built from sparse vectors, which the public decoder corrects. The parameters bound the probability that decoding fails below $2^{-127},$ $2^{-192},$ and $2^{-256}$ for the three security levels. These equations are HQC-PKE in the [current specification, version 5.1](https://pqc-hqc.org/doc/hqc_specifications_v5.1.pdf), dated November 9, 2026.

An attacker sees $h,$ $s,$ $u,$ and $v$ but not $y.$ Recovering the sparse secrets from $s=x+hy$ is an instance of decoding a random quasi-cyclic code. Lattice schemes also hide secrets with noise, but there the noise is small integers and the hard problems are geometric; here the noise is a vector with few nonzero bits.

## From encryption to key encapsulation

A KEM gives the sender a shared key and a ciphertext that lets the holder of the private key recover the same key. Applications then derive keys for authenticated symmetric encryption.

HQC's encapsulation draws a random message and a salt and hashes them, together with a hash of the public key, into the shared key and the randomness for encryption. Decapsulation decodes a candidate message, repeats the encryption, and compares the result with the entire received ciphertext. If they differ, it returns a rejection key derived from a secret value and the ciphertext. It returns no flag that would reveal whether decoding succeeded. This implicit rejection is part of the v5.1 specification.

[NIST selected HQC for standardization in March 2025](https://csrc.nist.gov/news/2025/hqc-announced-as-a-4th-round-selection), and [standardization is still underway](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography). Our implementation follows the HQC team's v5.1 specification.

## The implementation

The implementation is written in Rust and supports HQC-1, HQC-3, and HQC-5. Polynomial products use Karatsuba multiplication over binary polynomials. Reed–Solomon decoding uses arithmetic in $\mathbb{F}_{2^8}$; Reed–Muller decoding uses a Hadamard transform. Secret-dependent choices in the arithmetic and the decoders are made with masks, and no table is indexed by a secret value. We read the compiled decapsulation branch by branch on Apple ARM, Linux ARM, and Linux x86-64.

One timing exception remains. The private vectors $x$ and $y$ are generated by rejection sampling, and v5.1's private key is a 32-byte seed, so decapsulation regenerates them. The number of rejected draws depends on the seed. It is the same for every decapsulation under a given key, but decapsulation as a whole is not constant time in the key.

Here is the API using a caller-supplied cryptographic random generator. The receiver creates the key pair; the sender encapsulates under its public key and sends the ciphertext.

```rust
use cryptography::Csprng;
use cryptography::vt::{Hqc, HqcCiphertext, HqcParameterSet};

fn example<R: Csprng>(rng: &mut R) {
    let params = HqcParameterSet::Hqc1;
    let (pk, sk) = Hqc::keygen(params, rng);

    let (ciphertext, sender_key) = Hqc::encaps(&pk, rng);
    let wire = ciphertext.to_wire_bytes();

    let received = HqcCiphertext::from_wire_bytes(params, &wire)
        .expect("ciphertext has the expected length");
    let receiver_key = Hqc::decaps(&sk, &received)
        .expect("matching parameter sets");
    assert_eq!(sender_key, receiver_key);
}
```

We reproduce all 300 known-answer records published with the HQC team's v5.1.0 release. The tests also check Reed–Solomon intermediate values and rejection of malformed ciphertexts, with rejection keys computed independently for all three parameter sets, for changes to each ciphertext component, for unused padding bits, and for a wrong private key. Secret-derived temporary buffers are wiped after use.

The **target NIST category** names the security strength claimed for a parameter set. [NIST defines five categories](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29) by comparing the resources needed to break a scheme with those needed for attacks on symmetric primitives. Categories **1, 3, and 5** use key search against **AES-128, AES-192, and AES-256**, respectively, as their benchmarks. Categories **2 and 4** use collision search against **SHA-256 and SHA-384**. The comparisons account for both classical and quantum attacks; the category numbers are not counts of security bits. HQC provides parameter sets targeting 1, 3, and 5.

The v5.1 wire sizes are:

| Parameter set | Target NIST category | Public key, bytes | Private-key seed, bytes | Ciphertext, bytes |
|---|---:|---:|---:|---:|
| HQC-1 | 1 | 2,241 | 32 | 4,433 |
| HQC-3 | 3 | 4,514 | 32 | 8,978 |
| HQC-5 | 5 | 7,237 | 32 | 14,421 |

All three produce a 32-byte shared secret. The private key holds the seed rather than the expanded vectors, trading computation in decapsulation for storage.

## Performance

These measurements were taken on November 30, 2026, on an idle Cortex-X925 pinned to CPU 9, with Rust 1.100.0. [Pilot](/blog/2026-03-06-performance-evaluation/) chose 50 to 184 rounds per operation from its stopping criteria, with 90% confidence intervals and a five-minute session limit per operation.

| Operation | Mean ± 90% confidence interval, ms |
|---|---:|
| HQC-1 key generation | 0.1648 ± 0.00009575 |
| HQC-1 encapsulation | 0.3536 ± 0.00017145 |
| HQC-1 decapsulation | 0.6941 ± 0.0005625 |
| HQC-3 key generation | 0.5021 ± 0.00025805 |
| HQC-3 encapsulation | 1.045 ± 0.0004201 |
| HQC-3 decapsulation | 1.963 ± 0.000611 |
| HQC-5 key generation | 1.164 ± 0.0004021 |
| HQC-5 encapsulation | 2.383 ± 0.0006155 |
| HQC-5 decapsulation | 4.517 ± 0.0034335 |

Encapsulation reuses one public key within each timed batch, so the cost of expanding it is amortized. Decapsulation costs about twice as much as encapsulation at every level because it regenerates $x,$ $y,$ and $s$ from the seed before decrypting and re-encrypting. HQC-5 operations cost 6.5 to 7.1 times their HQC-1 counterparts, close to the factor of 6.5 that Karatsuba's $n^{\log_2 3}$ cost predicts from the two ring lengths.

*Photograph from the Naval Postgraduate School's [Hamming resources](https://nps.edu/web/cs/hamming-resources).*

## References

1. Richard W. Hamming. [“Error Detecting and Error Correcting Codes.”](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x) *Bell System Technical Journal*, 29(2), pp. 147–160, April 1950.
2. Carlos Aguilar-Melchor, Olivier Blazy, Jean-Christophe Deneuville, Philippe Gaborit, and Gilles Zémor. [“Efficient Encryption From Random Quasi-Cyclic Codes.”](https://doi.org/10.1109/TIT.2018.2804444) *IEEE Transactions on Information Theory*, 64(5), pp. 3927–3943, May 2018. [Open preprint.](https://arxiv.org/abs/1612.05572)
3. Nicolas Aragon, Philippe Gaborit, and Gilles Zémor. [“HQC-RMRS, an Instantiation of the HQC Encryption Framework with a More Efficient Auxiliary Error-Correcting Code.”](https://arxiv.org/abs/2005.10741) arXiv:2005.10741, May 21, 2020.
4. Philippe Gaborit and colleagues. [*Hamming Quasi-Cyclic (HQC).*](https://pqc-hqc.org/doc/hqc_specifications_v5.1.pdf) Version 5.1, November 9, 2026, especially Sections 3.5–3.7 on coding, encryption, and key encapsulation, and Section 4 on parameters and sizes.
5. Gorjan Alagic and colleagues. [*Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process.*](https://csrc.nist.gov/pubs/ir/8545/final) NIST IR 8545, March 2025.
6. NIST. [“HQC Announced as a 4th Round Selection.”](https://csrc.nist.gov/news/2025/hqc-announced-as-a-4th-round-selection) March 11, 2025.
7. Elaine Barker and colleagues. [*Considerations for Achieving Crypto Agility: Strategies and Practices.*](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final) NIST CSWP 39-upd1, December 19, 2025, updated June 29, 2026.
8. Classic McEliece team. [*Classic McEliece: Cryptosystem Specification.*](https://classic.mceliece.org/mceliece-spec-20221023.pdf) October 23, 2022.
9. NIST. [“Security Strength Categories.”](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29) Section 4.A.5 of the post-quantum cryptography submission evaluation criteria.
10. Miklós Ajtai and Cynthia Dwork. [“A Public-Key Cryptosystem with Worst-Case/Average-Case Equivalence.”](https://doi.org/10.1145/258533.258604) *Proceedings of the 29th Annual ACM Symposium on Theory of Computing*, pp. 284–293, May 1997.
