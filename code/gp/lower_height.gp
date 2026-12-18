\\ (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
\\ Provided as is, without warranty of any kind; the authors accept no liability for any use.
x='x;
f2 = x^23 + 46*x^21 - 598*x^20 + 1679*x^19 - 21620*x^18 + 127420*x^17 - 361974*x^16 + 2223732*x^15 - 9392096*x^14 + 17344116*x^13 - 71999476*x^12 + 320807726*x^11 - 436105484*x^10 + 83587888*x^9 - 2463757240*x^8 + 9451874955*x^7 - 5728074376*x^6 - 26037806834*x^5 + 63691532334*x^4 - 67357061907*x^3 + 38754121124*x^2 - 11217790920*x + 1243077066;
g = x^23 + 23*x^22 + 299*x^21 + 2139*x^20 + 8234*x^19 - 8510*x^18 - 280094*x^17 - 1592842*x^16 - 3657782*x^15 + 3526406*x^14 + 44362906*x^13 + 63064206*x^12 - 221821982*x^11 - 727073654*x^10 + 229352458*x^9 + 1938799398*x^8 - 1207282236*x^7 - 435568756*x^6 + 1165914252*x^5 + 727883760*x^4 - 482357150*x^3 - 983586582*x^2 + 60455178*x + 242325562;
if (subst(f2,x,x+1) != g, error("translation identity failed"));
print("g = f2(x+1): PASS");
print("height f2 = ", vecmax(abs(Vec(f2))));
print("height g  = ", vecmax(abs(Vec(g))));
print("polisirreducible(g) = ", polisirreducible(g));
