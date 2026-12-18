\\ (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
\\ Provided as is, without warranty of any kind; the authors accept no liability for any use.
f = x^23 + 46*x^21 - 598*x^20 + 1679*x^19 - 21620*x^18 + 127420*x^17 - 361974*x^16 + 2223732*x^15 - 9392096*x^14 + 17344116*x^13 - 71999476*x^12 + 320807726*x^11 - 436105484*x^10 + 83587888*x^9 - 2463757240*x^8 + 9451874955*x^7 - 5728074376*x^6 - 26037806834*x^5 + 63691532334*x^4 - 67357061907*x^3 + 38754121124*x^2 - 11217790920*x + 1243077066;
H(P) = vecmax(apply(abs, Vec(P)));
g = subst(f, x, x + 1);
B = H(g);
if (B != 1938799398 || H(f) != 67357061907 || !polisirreducible(f), error("heights or irreducibility"));
c3 = polcoef(subst(f, x, x + k), 20, x);
if (c3 != 1771*k^3 + 966*k - 598, error("C3"));
if (subst(c3, k, 104) <= B || subst(c3, k, -104) >= -B, error("cutoff"));
best = vector(209, i, H(subst(f, x, x + i - 105)));
if (vecmin(best) != B || #select(v -> v == B, best) != 1 || best[106] != B, error("translate sweep"));
print("PARI_TRANSLATE: unique minimum at k = 1 over [-104,104]: PASS");
D = abs(poldisc(f)); Rs = abs(polresultant(f, f''));
if (factor(gcd(D, Rs)) != [2, 44; 23, 23], error("triple-root gcd"));
print("PARI_GCD: gcd(|Disc f|, |Res(f,f'')|) = 2^44 * 23^23: PASS");
if (#select(r -> (subst(f, x, r) % 4) != 2, [0,1,2,3]), error("mod 4"));
if (Mod(f, 23) != Mod((x - 1)^23, 23) || subst(f, x, 1) % 529 != 184 || subst(f', x, 1) % 23, error("23-adic"));
print("PARI_LOCAL: f(r) = 2 mod 4 for all r; f = (x-1)^23 mod 23, f(1) = 184 mod 529, 23 | f'(1): PASS");
K = nfinit([f, 10^6]); if (#nfcertify(K), error("uncertified")); d = K.disc;
if (factor(abs(d))[,1]~ != [2, 7, 23], error("field discriminant primes"));
print("PARI_FIELD: the degree-23 field is ramified exactly at 2, 7, 23: PASS");
print("M23_PARI_PASS");
quit;
