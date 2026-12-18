# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
g1 := (1,11)(2,23)(3,8)(4,16)(5,21)(7,20)(15,19)(18,22);;
g2 := (1,2,11,10,16,9,6,3,23,19,20,14,21,17,4,8,22,5,18,15,13,7,12);;
g3 := (1,2,3,4,10,11,12,7,19,18,8,6,9,16,17,21,22,5,14,20,13,15,23);;
Assert(0, g3*g2*g1 = ());
G := Group(g1, g2, g3);;
Assert(0, Size(G) = 10200960 and IsSimple(G) and IsTransitive(G, [1..23]));
Assert(0, TransitiveIdentification(G) = TransitiveIdentification(MathieuGroup(23)));
Assert(0, Collected(CycleLengths(g1, [1..23])) = [[1,7],[2,8]]);
Assert(0, CycleLengths(g2, [1..23]) = [23] and CycleLengths(g3, [1..23]) = [23]);
Assert(0, not IsConjugate(G, g2, g3));
ind := (23 - Length(Cycles(g1, [1..23]))) + 22 + 22;;
genus := (ind - 2*23 + 2) / 2;;
Assert(0, genus = 4);
Print("MONODROMY: (g1,g2,g3) generate M23, product 1, cycle types 2^8 1^7, 23, 23; 23-cycles in distinct classes; genus ", genus, ": PASS\n");
tbl := CharacterTable(G);;
ccl := ConjugacyClasses(tbl);;
cls := List([g1, g2, g3], g -> PositionProperty(ccl, c -> g in c));;
sizes := SizesConjugacyClasses(tbl);;
irr := Irr(tbl);;
N := sizes[cls[1]] * sizes[cls[2]] * sizes[cls[3]] / Size(G) * Sum(irr, chi -> chi[cls[1]] * chi[cls[2]] * chi[cls[3]] / chi[1]);;
Assert(0, IsInt(N));
Print("NIELSEN: class triples (2, 23A, 23B) with product 1: ", N, "; Nielsen class size N/|G| = ", N / Size(G), "\n");
Assert(0, N / Size(G) = 7);
Print("M23_GAP_MONODROMY_PASS\n");
QUIT;
