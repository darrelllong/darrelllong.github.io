---
title: "Oil and Vinegar: Post-Quantum Signatures"
date: "2026-11-30"
tags: ["cryptography", "mathematics", "post-quantum", "rust"]
excerpt: "A new quantum-algorithm result for module lattices prompted our Rust implementation of Unbalanced Oil and Vinegar. The mathematics, performance, and case for cryptographic agility."
---

![A woman's hand dipping a piece of baguette into a shallow dish of olive oil and balsamic vinegar, with a glass of red wine in the background.](/posts/images/uov-oil-and-vinegar-trattoria.png)

The reason we have a UOV implementation now is Anthropic's November 2026 paper, [*Galactic quasi-polynomial quantum algorithms for integral and module lattices*](https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf). It presents new quantum algorithms for several structured lattice problems. That is a concrete reason to have an alternative based on different mathematics.

Our [cryptography library](https://github.com/darrelllong/cryptography) already implements the module-lattice schemes ML-KEM and ML-DSA. We have now added **Unbalanced Oil and Vinegar (UOV)**, a digital signature scheme based on multivariate quadratic equations over finite fields. Our implementation is written in Rust from the UOV team's NIST round-three submission, [version 3.0, dated August 30, 2026](https://csrc.nist.gov/csrc/media/Projects/pqc-dig-sig/documents/UOV_Specification_R3.pdf). It implements all four recommended parameter sets and all three key-storage variants.

UOV produces short signatures and supports fast signing and verification with expanded keys. Its public keys are large. Understanding that tradeoff requires looking at the equations: the public key describes a quadratic map, while the private key lets the signer reduce its inversion to linear algebra.

## Quadratic equations with a hidden structure

A digital signature binds a message to a private key. Anyone holding the corresponding public key can check the signature. In UOV, the public key is a collection of $m$ quadratic polynomials in $n$ variables over a finite field $\mathbb{F}_q.$ Together they define a map

$$
P:\mathbb{F}_q^n\longrightarrow\mathbb{F}_q^m.
$$

Evaluating these polynomials is straightforward. Signing requires finding a vector $s$ that maps to a target $t$ derived from the message:

$$
P(s)=t.
$$

The private key provides a *trapdoor*: information that makes finding such a preimage efficient.

To see how it works, begin in the signer's private coordinate system. Divide the variables into $v$ vinegar variables, $a_1,\ldots,a_v,$ and $m$ oil variables, $o_1,\ldots,o_m,$ with $n=v+m.$ Consider the homogeneous quadratic forms used by the current construction:

$$
F_i(a,o)=
\sum_{1\leq j\leq k\leq v}\alpha_{i,j,k}a_ja_k
+\sum_{j=1}^{v}\sum_{k=1}^{m}\beta_{i,j,k}a_jo_k,
\qquad 1\leq i\leq m.
$$

There are vinegar–vinegar products and vinegar–oil products, but **no oil–oil products**. In particular, there are no terms $o_jo_k,$ including squares $o_j^2.$

Once we choose values for the vinegar variables, every remaining equation is linear in the oil variables. Write

$$
b_i(a)=\sum_{j\leq k}\alpha_{i,j,k}a_ja_k,
\qquad
A_{i,k}(a)=\sum_{j=1}^{v}\beta_{i,j,k}a_j.
$$

Then finding $F(a,o)=t$ amounts to solving

$$
A(a)o=t-b(a),
$$

an $m\times m$ linear system. Gaussian elimination finds the oil variables when the matrix is invertible. If it is singular, the signer chooses another vinegar vector and tries again.

The public equations hide this division. In the usual description, an invertible secret linear transformation $T$ mixes the coordinates, and the public map is $P=F\circ T.$ The signer solves $F(a,o)=t$ and publishes $s=T^{-1}(a,o).$ Verification checks $P(s)=t.$ The verifier needs neither $T$ nor the oil–vinegar division.

The name *unbalanced* means there are more vinegar variables than oil variables: $v>m.$ Patarin's original balanced construction had equal numbers. [Kipnis and Shamir's 1998 attack](https://doi.org/10.1007/BFb0055733) recovered its hidden structure. [Kipnis, Patarin, and Goubin introduced UOV in 1999](https://doi.org/10.1007/3-540-48910-X_15), changing that balance and analyzing the resulting construction.

## A small example

For an example we can calculate by hand, work modulo 7, with three vinegar variables $a,b,c$ and two oil variables $x,y:$

$$
\begin{aligned}
F_1&=a^2+ab+ax+by,\\
F_2&=b^2+c^2+bx+cy.
\end{aligned}
$$

Choose $(a,b,c)=(1,2,3)$ and target $t=(0,2).$ Substituting the vinegar values gives

$$
\begin{aligned}
x+2y&=4\pmod 7,\\
2x+3y&=3\pmod 7.
\end{aligned}
$$

Subtracting twice the first equation from the second gives $-y=2\pmod 7,$ so $y=5$ and $x=1.$ Substitution in the original forms gives $F_1=14=0\pmod 7$ and $F_2=30=2\pmod 7.$

This example shows the signing calculation in private coordinates. The public key would contain the equations after the secret change of coordinates. The actual parameter sets use much larger systems over $\mathbb{F}_{16}$ or $\mathbb{F}_{256}.$

These fields are not integers modulo 16 or 256. Their elements are binary polynomials, reduced modulo an irreducible polynomial. In this implementation,

$$
\begin{aligned}
\mathbb{F}_{16}&=\mathbb{F}_2[z]/(z^4+z+1),\\
\mathbb{F}_{256}&=\mathbb{F}_2[z]/(z^8+z^4+z^3+z+1).
\end{aligned}
$$

Addition is bitwise exclusive-or. Multiplication is polynomial multiplication followed by reduction. Every nonzero element has an inverse, which is what the linear solver needs.

## The oil subspace in the submission

The current specification expresses the trapdoor as a hidden *oil subspace*. This gives a direct connection between the preceding explanation and our implementation.

Let $O$ be a secret $v\times m$ matrix. In the preceding notation, the secret change of coordinates is $T^{-1}(a,o)=(a+Oo,o).$ The oil subspace consists of vectors

$$
\mathcal{O}=\left\{
\begin{pmatrix}Oo\\o\end{pmatrix}
:o\in\mathbb{F}_q^m
\right\}.
$$

Each public quadratic form vanishes on this subspace. Write its coefficient matrix in blocks:

$$
P_i=
\begin{pmatrix}
P_i^{(1)}&P_i^{(2)}\\
0&P_i^{(3)}
\end{pmatrix},
\qquad P_i(s)=s^TP_i s.
$$

Key generation obtains $P_i^{(1)}$ and $P_i^{(2)}$ from a public seed. It constructs $P_i^{(3)}$ so that $P_i(Oo,o)=0$ for every $o.$ In matrix form,

$$
P_i^{(3)}=\operatorname{Upper}\!\left(
-O^TP_i^{(1)}O-O^TP_i^{(2)}
\right).
$$

Here $\operatorname{Upper}$ retains the diagonal and combines each pair of off-diagonal entries into one upper-triangular entry. This preserves the represented quadratic polynomial without storing each cross term twice.

For a chosen vinegar vector $a,$ the signer looks for a signature vector of the form

$$
s=\begin{pmatrix}a+Oo\\o\end{pmatrix}.
$$

Expanding $s^TP_i s$ cancels the terms quadratic in $o.$ Define

$$
S_i=(P_i^{(1)}+P_i^{(1)T})O+P_i^{(2)}.
$$

The remaining equations are

$$
(a^TS_i)o=t_i-a^TP_i^{(1)}a,
\qquad i=1,\ldots,m.
$$

These are the rows of the linear system solved by the implementation. The secret matrix $O$ identifies the directions in which the quadratic terms vanish. A verifier sees the resulting public quadratic forms, including the generally nonzero $P_i^{(3)}$ blocks in public coordinates, without knowing that subspace.

The signature also includes a 16-byte random salt. SHAKE256 hashes the message followed by the salt to obtain $t.$ The vinegar vector is derived with SHAKE256 from the message, salt, secret seed, and a retry counter. The signer tries at most 256 counter values. The encoded signature is the vector $s$ followed by the salt; verification recomputes the target and evaluates the public map.

## How UOV differs from lattice cryptography

Lattice cryptography starts from a different class of problems. A lattice is the set of integer linear combinations of a collection of basis vectors. Cryptographic constructions use the difficulty of finding suitably short vectors, or recovering small secrets from noisy modular linear equations.

For example, a simplified Learning With Errors relation is

$$
t=As+e\pmod q,
$$

where $A$ is public and $s$ and $e$ have small entries. The error vector $e$ prevents ordinary linear elimination from recovering the secret. Module constructions organize these values as vectors and matrices of polynomials. Short Integer Solution problems ask for a nonzero short vector satisfying a modular relation such as $Az=0\pmod q.$

ML-DSA, derived from [CRYSTALS-Dilithium](https://pq-crystals.org/dilithium/data/dilithium-specification-round3-20210208.pdf), uses module-lattice assumptions. Its signing algorithm constructs a commitment and a hash-derived challenge, then uses rejection sampling to keep the response within the required bounds and control what it reveals about the secret. It does not invert a quadratic map by recovering oil variables.

Both families are studied for resistance to quantum attacks. Shor's algorithms for factoring and discrete logarithms do not directly solve their underlying problems. For UOV, the known quantum attacks apply Grover's algorithm to exhaustive-search components of classical attacks. The resulting speedup is at most quadratic and is accounted for in the recommended parameters, as described in Section 4.8 of the UOV specification. Structured lattice problems admit other quantum approaches, including the algorithms discussed below.

| Property | UOV | ML-DSA |
|---|---|---|
| Mathematical structure | Quadratic forms over a small finite field | Modules over a polynomial ring modulo $q$ |
| Secret information | A hidden oil subspace | Short secret polynomial vectors |
| Signing calculation | Fix vinegar variables and solve a linear system | Form a response to a hash-derived challenge, with rejection sampling |
| Verification | Evaluate quadratic forms | Check the challenge, response bounds, and associated hints |
| Main size tradeoff | Short signatures, large public keys | Smaller public keys, larger signatures |

UOV's security depends on the difficulty of forging for its particular distribution of structured public maps. General statements about the difficulty of solving quadratic systems do not establish the security of those maps. Recovering the oil subspace is another route to forgery, and attacks on that structure affect parameter selection. [Beullens's 2021 analysis](https://doi.org/10.1007/978-3-030-77870-5_13) develops attacks on UOV and Rainbow; the current submission incorporates subsequent analysis as well.

NIST's [May 2026 status report](https://csrc.nist.gov/pubs/ir/8610/final) advanced UOV to the third round of its additional-signature process. Its discussion of the wedge attack describes how exterior products expose the hidden oil subspace, reducing the estimated security of three earlier parameter sets. A subsequent attack exploiting the small field characteristic brought `uov-Ip`, `uov-III`, and `uov-V` below their target security strengths. The August 2026 submission revises those three sets; `uov-Is` is unchanged. Our implementation uses the revised parameters. UOV remains a candidate; ML-DSA is standardized in [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final).

## The new lattice result

The [Anthropic paper](https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf) gives quasi-polynomial quantum algorithms for module lattices over $\mathbb{Z}[x]/(x^n+1),$ where $n$ is a power of two and the module rank is at most polylogarithmic in $n.$ Its results include search Module-LWE with short secrets and errors under specified modulus and noise conditions. Quasi-polynomial time has the form

$$
2^{(\log n)^{O(1)}}.
$$

Sections 9.6 and 12.5 describe asymptotic parameter families extending ML-KEM and ML-DSA as the ring degree grows. Those families are not the fixed parameter sets in the standards. The ML-DSA discussion concerns key recovery; the paper does not treat ML-DSA's Module-SIS parameters. The authors call the algorithms *galactic*, in the sense discussed by [Richard Lipton](https://rjlipton.com/2010/10/23/galactic-algorithms/): favorable asymptotic bounds with costs that make the algorithms impractical at realistic input sizes. They explicitly state that the algorithms are impractical for the standardized parameters; their success-probability bounds for ML-DSA's rounded samples are also uninformative at those parameters. The result does not establish a practical break of ML-KEM or ML-DSA.

It does change what we know about algorithms for this structured family. As Lipton explains, a galactic algorithm can introduce techniques that later lead to practical algorithms. That is enough to motivate implementing a signature scheme whose security rests on a different problem. UOV supplies that alternative for signatures; it does not perform ML-KEM's key-encapsulation function.

## Two kinds of cryptographic security

**Information-theoretic security** can make learning a secret from the ciphertext impossible, even with unlimited computation. A true one-time pad uses a uniformly random secret key, independent of the message, as long as the message, and used only once. Every possible plaintext of that length is consistent with the ciphertext under exactly one possible pad. Exhaustive search produces all of them; the ciphertext supplies no way to identify the right one. More precisely, each message remains exactly as probable as it was before the ciphertext was observed. All messages are equally likely afterward if they were equally likely beforehand. This is [Shannon's perfect secrecy](https://pages.cs.wisc.edu/~rist/642-fall-2014/shannon-secrecy.pdf).

**Computational security** rests on the difficulty of carrying out an attack. A solution can be found in principle, and there may be an efficient way to recognize it. For UOV, an attacker can check a candidate forgery with the public verification algorithm. The security claim is that producing a valid forgery without the private key requires infeasible computation. Our public-key schemes depend on this kind of security and on [assumptions about computational difficulty](https://www.wisdom.weizmann.ac.il/~oded/foc-book.html).

We want the required work to exceed any physically realizable attack budget. Saying that the universe should reach heat death before the computation finishes expresses that ambition. A concrete security claim must specify the computational model, resources, and attack success probability. The estimate depends on the algorithms available to the attacker, including quantum algorithms. A new attack can reduce the required work enough to make the attack feasible.

## Cryptographic agility

We live in uncertain times. It is stupid to be wedded to a single cryptographic algorithm. An unpleasant surprise means we were wrong about computational infeasibility: some clever person or robot found a flaw or an attack fast enough to be feasible. We need to be able to replace an unsafe algorithm without rebuilding every system that depends on it.

The biggest surprise would be $P=NP$ with a non-galactic algorithm: constants and polynomial degrees small enough to make attacks feasible at cryptographic sizes. Most complexity theorists expect $P\ne NP,$ a view reflected in [William Gasarch's surveys](https://www.cs.umd.edu/~gasarch/papers/poll3.pdf), but we have no proof.

Even a proof that $P\ne NP$ would establish only that some problems with efficiently checkable solutions cannot be solved in polynomial time in the worst case. Cryptography needs hardness for the instances produced by its actual key-generation procedure. A generally difficult problem can have easy special cases, and a cryptosystem can inadvertently generate them. Proving $P\ne NP$ would not by itself establish the average-case hardness that cryptography requires, much less the security of a particular construction. [Goldreich's discussion of computational difficulty](https://www.wisdom.weizmann.ac.il/~oded/foc-book.html) explains this distinction. A separation between classical complexity classes would not, by itself, rule out efficient quantum attacks either.

**Cryptographic agility** is the ability to change algorithms, parameters, and keys while keeping a system operational. NIST treats it as a design requirement across protocols, applications, libraries, and infrastructure in [*Considerations for Achieving Crypto Agility*](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final).

That requires more than a common signing function. Formats must identify the algorithm and parameter set, and accommodate different key and signature lengths. Systems need a tested way to distribute replacement public keys, update verifiers, and retire an algorithm. Algorithm selection must be authenticated so an attacker cannot force a fallback to a weaker choice. These provisions belong in the design before a break forces the transition.

UOV provides an alternative based on a different mathematical problem from module-lattice signatures. That diversity is useful when planning replacements. Having several implementations in a library is a starting point; the applications using them must also be able to make the switch.

Key establishment needs the same diversity. UOV cannot replace a key-encapsulation mechanism (KEM). A signature authenticates a message; a KEM lets two parties establish a shared secret over a public channel. UOV can authenticate a key exchange, but it cannot keep that exchange's shared secret confidential if the underlying KEM is broken. Our library's ML-KEM and NTRU KEMs both rely on lattice problems, so UOV leaves that part of the work unfinished.

[HQC](https://pqc-hqc.org/index.html), or Hamming Quasi-Cyclic, provides a different foundation for key encapsulation: the difficulty of decoding certain error-correcting codes. NIST [selected HQC for standardization in March 2025](https://csrc.nist.gov/news/2025/hqc-announced-as-a-4th-round-selection), and [standardization is still underway](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography). Adding a code-based KEM would give us an alternative for key establishment as well as for signatures.

We'll have more to say about HQC later.

## Key and signature sizes

The round-three parameters and wire sizes are:

| Set | Target NIST category | Field size $q$ | Vinegar $v$ | Oil $m$ | Expanded public key, bytes | Compressed public key, bytes | Signature, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| uov-Ip | 1 | 256 | 74 | 45 | 321,300 | 46,591 | 135 |
| uov-Is | 1 | 16 | 96 | 64 | 412,160 | 66,576 | 96 |
| uov-III | 3 | 256 | 121 | 72 | 1,347,912 | 189,232 | 209 |
| uov-V | 5 | 256 | 163 | 96 | 3,232,320 | 446,992 | 275 |

These values come from Tables 1 and 4 of the [UOV specification](https://csrc.nist.gov/csrc/media/Projects/pqc-dig-sig/documents/UOV_Specification_R3.pdf). Signature sizes include the salt. The two category-1 sets emphasize different costs: `Ip` has the smaller public key, while `Is` has the shorter signature.

An expanded public key stores $m$ quadratic forms, each with $n(n+1)/2$ coefficients. Its size is therefore

$$
\frac{mn(n+1)}{2}\,\frac{\log_2q}{8}\text{ bytes}.
$$

A compressed public key stores a 16-byte seed and the $P^{(3)}$ blocks. The other coefficients are regenerated from the seed. Its size is

$$
16+\frac{m^2(m+1)}{2}\,\frac{\log_2q}{8}\text{ bytes}.
$$

The compact secret key is a 32-byte seed in every set. Expanding it reconstructs the secret matrix and precomputed data used for faster signing.

For a comparison at category 3, UOV-III has a 189,232-byte compressed public key and a 209-byte signature. ML-DSA-65 has a 1,952-byte public key and a 3,309-byte signature, according to [FIPS 204, Table 2](https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.204.pdf). A system that distributes a public key once and verifies many signatures can amortize UOV's key cost. A system that repeatedly transmits a new key with a signature has a different balance of costs.

## The Rust implementation

The implementation follows the submission's three storage variants:

| Variant | Public key | Private key |
|---|---|---|
| `Classic` | Expanded | Expanded |
| `Pkc` | Compressed | Expanded |
| `PkcSkc` | Compressed | Compact seed |

For the same seed and parameter set, these are representations of the same key pair. Signatures verify across the corresponding key forms. The reference implementation serves as a test oracle; the Rust signing and verification paths do not call C code.

The main work is finite-field arithmetic and matrix operations. The code packs sixteen $\mathbb{F}_{16}$ elements or eight $\mathbb{F}_{256}$ elements into a 64-bit word. A scalar multiplication operates across those packed elements using shifts, masks, and exclusive-or. Inversion uses a fixed exponentiation sequence. SHAKE256 and AES-128-CTR come from the library's existing modules.

The signing solver uses masked row operations. Scratch buffers are reused across attempts. The number of attempts can vary when a matrix is singular, so the total signing time can vary. The API lives under `cryptography::vt`, whose default rule is to assume variable timing. Its documentation lists UOV signing as an exception for avoiding secret-dependent branches, table indices, and divisions. The repository includes compiler-output checks for the two fields on Apple ARM, Linux ARM, and Linux x86-64.

Compact-key signing follows the round-three submission's optimization, credited to Amagasa, Ueno, and Homma: it forms each row $a^TS_i$ without explicitly building the $S_i$ matrices. It still regenerates all the $P^{(1)}$ and $P^{(2)}$ blocks for every signature. This saves the matrix products used to build $S,$ but the signer still needs substantial working storage. Compressed-key verification streams public coefficients in 4 KiB chunks and skips those belonging to monomials whose value is zero, using the specification's *lazy sampling*. Streaming reduces the verifier's working storage. Expanded keys retain precomputed values for repeated operations.

Here is the API using a caller-supplied cryptographic random generator:

```rust
use cryptography::Csprng;
use cryptography::vt::{Uov, UovParameterSet, UovVariant};

fn example<R: Csprng>(rng: &mut R) {
    let message = b"release manifest";
    let (pk, sk) = Uov::keygen(
        UovParameterSet::UovIs,
        UovVariant::PkcSkc,
        rng,
    );

    let signature = Uov::sign(&sk, message, rng).expect("signing failed");
    assert!(Uov::verify(&pk, message, &signature));
    assert!(!Uov::verify(&pk, b"altered manifest", &signature));

    let expanded_pk = pk.expand();
    assert!(Uov::verify(&expanded_pk, message, &signature));
}
```

The known-answer tests contain ten records per parameter set, generated from the submission's reference implementation through NIST's test harness. They check signatures byte for byte and compare SHA-256 digests of the large key encodings. The release-mode test replays all forty records, checking key expansion, signing with both private-key forms, and verification with both public-key forms. Additional tests cover field arithmetic, singular systems, encodings, and altered signatures.

## Performance

The repository's November 30 measurements were taken on `baase`, an ARM Cortex-X925 host, pinned to CPU 9 while the machine was idle, using rustc 1.100.0. These recorded results precede the latest implementation changes.

We use [Pilot, described in my post on performance evaluation](/blog/2026-03-06-performance-evaluation/), to determine how much measurement each benchmark needs. It checks the accumulating readings for autocorrelation and uses a confidence-interval target to decide when enough data have been collected. The experiment specifies the statistical requirements; Pilot determines the number of rounds needed to meet them.

These measurements used Pilot's `normal` preset, a 90% confidence level, and a 300-second session limit per case. The preset requires at least 50 samples and an interval width no greater than 10% of the mean, with an autocorrelation limit of 0.2. Fifty is a minimum, not an instruction to stop after fifty rounds. The reported classic operations finished at that minimum; compact-key generation for `uov-Ip`, for example, required 147 rounds. Each round runs a batch of operations and reports the time per operation.

For the classic variant, the reported times are:

| Set | Key generation, ms | Signing, µs | Verification, µs |
|---|---:|---:|---:|
| uov-Ip | 2.745 | 102.4 | 43.98 |
| uov-Is | 3.420 | 88.87 | 39.57 |
| uov-III | 14.44 | 370.7 | 113.1 |
| uov-V | 42.54 | 850.9 | 185.4 |

For `uov-Is`, the full 90% confidence-interval widths were 0.01163 ms for key generation, 0.9545 µs for signing, and 0.08669 µs for verification. These are interval widths, not plus-or-minus errors.

Keeping keys compressed increases the per-operation work:

| Set | Signing with compact secret key, ms | Verification with compressed public key, ms |
|---|---:|---:|
| uov-Ip | 1.048 | 0.8689 |
| uov-Is | 1.258 | 1.025 |
| uov-III | 4.022 | 3.447 |
| uov-V | 9.652 | 8.167 |

For `uov-Is`, the full 90% interval widths were 0.004048 ms for compact-key signing and 0.009221 ms for compressed-key verification. The repository's performance report contains the intervals and Pilot's resulting round counts for every set and operation.

The benchmark driver uses a 32-byte message. Key generation is outside the signing timer; key generation and signature creation are outside the verification timer. Verification repeatedly checks the same signature with the same key. These measurements describe repeated operations on resident data and exclude application-level key distribution and serialization.

For `uov-Is`, verification with the compressed public key takes about 26 times as long as verification with the expanded key. Expanding a frequently used public key once avoids regenerating its coefficients for each signature. The application can store the compressed form and retain the expanded form while using it.

The library repository includes the code, test vectors, complete performance report, and instructions for reproducing the measurements.

## References

1. Aviad Kipnis and Adi Shamir. [“Cryptanalysis of the Oil and Vinegar Signature Scheme.”](https://doi.org/10.1007/BFb0055733) *CRYPTO '98*, LNCS 1462, pp. 257–266, 1998.
2. Aviad Kipnis, Jacques Patarin, and Louis Goubin. [“Unbalanced Oil and Vinegar Signature Schemes.”](https://doi.org/10.1007/3-540-48910-X_15) *EUROCRYPT '99*, LNCS 1592, pp. 206–222, 1999.
3. Ward Beullens. [“Improved Cryptanalysis of UOV and Rainbow.”](https://doi.org/10.1007/978-3-030-77870-5_13) *EUROCRYPT 2021*, LNCS 12696, pp. 348–373, 2021.
4. Ward Beullens, Ming-Shing Chen, Shih-Hao Hung, Matthias J. Kannwischer, Bo-Yuan Peng, Cheng-Jhih Shih, and Bo-Yin Yang. [“Oil and Vinegar: Modern Parameters and Implementations.”](https://troll.iis.sinica.edu.tw/by-publ/recent/uov-impl-2023.pdf) *IACR Transactions on Cryptographic Hardware and Embedded Systems*, 2023(3), pp. 321–365.
5. Ward Beullens and colleagues. [*UOV: Unbalanced Oil and Vinegar. Algorithm Specifications and Supporting Documentation.*](https://csrc.nist.gov/csrc/media/Projects/pqc-dig-sig/documents/UOV_Specification_R3.pdf) Version 3.0, August 30, 2026. [NIST submission package.](https://csrc.nist.gov/csrc/media/Projects/pqc-dig-sig/documents/UOV-R3.zip)
6. Shi Bai and colleagues. [*CRYSTALS-Dilithium: Algorithm Specifications and Supporting Documentation.*](https://pq-crystals.org/dilithium/data/dilithium-specification-round3-20210208.pdf) Version 3.1, February 8, 2021.
7. NIST. [*Module-Lattice-Based Digital Signature Standard.*](https://csrc.nist.gov/pubs/fips/204/final) FIPS 204, August 13, 2024.
8. Gorjan Alagic and colleagues. [*Status Report on the Second Round of the Additional Digital Signature Schemes for the NIST Post-Quantum Cryptography Standardization Process.*](https://csrc.nist.gov/pubs/ir/8610/final) NIST IR 8610, May 2026.
9. Oded Goldreich. [*Foundations of Cryptography*, Volume 1: Basic Tools.](https://www.wisdom.weizmann.ac.il/~oded/foc-book.html) Cambridge University Press, 2001, Chapter 2, “Computational Difficulty.”
10. Elaine Barker and colleagues. [*Considerations for Achieving Crypto Agility: Strategies and Practices.*](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final) NIST CSWP 39-upd1, December 19, 2025, updated June 29, 2026.
11. Anthropic. [*Galactic quasi-polynomial quantum algorithms for integral and module lattices.*](https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf) November 2026, especially Sections 9.1, 9.6, and 12.5.
12. Claude E. Shannon. [“Communication Theory of Secrecy Systems.”](https://pages.cs.wisc.edu/~rist/642-fall-2014/shannon-secrecy.pdf) *Bell System Technical Journal*, 28(4), pp. 656–715, October 1949.
13. Richard J. Lipton. [“Galactic Algorithms.”](https://rjlipton.com/2010/10/23/galactic-algorithms/) *Gödel's Lost Letter and P=NP*, October 23, 2010.
14. William I. Gasarch. [“The Third P =? NP Poll.”](https://www.cs.umd.edu/~gasarch/papers/poll3.pdf) *ACM SIGACT News*, 50(1), March 2019.
