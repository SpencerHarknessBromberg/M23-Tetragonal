-- (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
-- Provided as is, without warranty of any kind; the authors accept no liability for any use.
set_option maxRecDepth 100000

def ceilOK (c j m : Nat) : Bool :=
  decide (23 * m + 19 * j ≥ c) && (m == 0 || decide (23 * (m - 1) + 19 * j < c))

def band (j : Nat) : Nat :=
  if j ≤ 4 then 18 - j else if j ≤ 10 then 19 - j else if j ≤ 15 then 20 - j else 21 - j

def canon (j : Nat) : Nat :=
  if j = 16 then 4 else band j

theorem bezout : (17 : Int) * 19 - 14 * 23 = 1 := by decide
theorem sqrt_minus23_mod31 : (15 * 15) % 31 = (31 - 23) % 31 := by decide
theorem jet_det_mod31 : ((4 : Int) * 27 - 28 * 25) % 31 = 28 := by decide
theorem ord_G_u : 22 * 19 = 418 := by decide
theorem ceiling_constant : 1 - 22 + (418 : Int) = 397 ∧ 22 * 18 + 1 = 397 := by decide
theorem weight_bound : 4 + 23 * 42 = 970 := by decide

theorem ceiling_table : (List.range 22).all (fun j => ceilOK 397 j (band j)) = true := by decide
theorem canonical_table : (List.range 22).all (fun j => ceilOK 396 j (canon j)) = true := by decide
theorem canonical_differs_only_at_16 :
    (List.range 22).filter (fun j => band j != canon j) = [16] := by decide

def slots : List (Nat × Nat) :=
  (List.range 22).flatMap (fun j => (List.range (43 - 2 * j)).map (fun k => (j, k)))

theorem slot_count : slots.length = 484 := by decide
theorem even_odd : (slots.filter (fun s => s.2 % 2 == 0)).length = 253 ∧
    (slots.filter (fun s => s.2 % 2 == 1)).length = 231 := by decide

def triangle : List (Nat × Nat) := slots.filter (fun s => s.2 % 2 == 1 && decide (s.1 ≥ 16))
theorem triangle_count : triangle.length = 15 := by decide
theorem triangle_weights :
    [33, 35, 37, 39, 41].map (fun w => (triangle.filter (fun s => s.2 + 2 * s.1 == w)).length)
      = [1, 2, 3, 4, 5] := by decide
theorem carrier : 253 + (231 - 15) = 469 := by decide

def evenSlots (j : Nat) : Nat := ((List.range 22).filter (fun l => decide (l ≥ band j) && decide (2 * l + 2 * j ≤ 42))).length
def oddSlots (j : Nat) : Nat := ((List.range 22).filter (fun l => decide (l ≥ band j) && decide (2 * l + 1 + 2 * j ≤ 42))).length
theorem seven_band_total : ((List.range 22).map (fun j => evenSlots j + oddSlots j)).foldl (· + ·) 0 = 86 := by decide
theorem seven_band_counts : 5 + 11 + 16 + 22 + 5 + 11 + 16 = 86 := by decide
theorem odd_vanishes_high : (List.range 22).all (fun j => j < 16 || oddSlots j == 0) = true := by decide
theorem row_counts : 85 + 85 - 2 = 168 ∧ 85 + 85 = 86 + 84 := by decide

def fcoeffs : List Int :=
  [1243077066, -11217790920, 38754121124, -67357061907, 63691532334, -26037806834,
   -5728074376, 9451874955, -2463757240, 83587888, -436105484, 320807726, -71999476,
   17344116, -9392096, 2223732, -361974, 127420, -21620, 1679, -598, 46, 0, 1]

def gcoeffs : List Int :=
  [242325562, 60455178, -983586582, -482357150, 727883760, 1165914252, -435568756,
   -1207282236, 1938799398, 229352458, -727073654, -221821982, 63064206, 44362906,
   3526406, -3657782, -1592842, -280094, 8234, -8510, 2139, 299, 23, 1]

def evalP (cs : List Int) (r : Int) : Int := cs.foldr (fun c acc => c + r * acc) 0
def height (cs : List Int) : Nat := cs.foldl (fun m c => max m c.natAbs) 0

theorem heights : height fcoeffs = 67357061907 ∧ height gcoeffs = 1938799398 := by decide

def C3 (k : Int) : Int := 1771 * k ^ 3 + 966 * k - 598
theorem C3_coeffs : (1 : Int) * 1771 = 1771 ∧ (0 : Int) * 231 = 0 ∧ (46 : Int) * 21 = 966 := by decide
theorem C3_cutoff : C3 104 > 1938799398 ∧ C3 (-104) < -1938799398 := by decide

theorem f_mod4 : [0, 1, 2, 3].map (fun r => evalP fcoeffs r % 4) = [2, 2, 2, 2] := by decide
theorem f_at_1 : evalP fcoeffs 1 % 529 = 184 := by decide
def fderiv (cs : List Int) : List Int := (cs.zipIdx.drop 1).map (fun p => p.1 * p.2)
theorem fprime_at_1 : evalP (fderiv fcoeffs) 1 % 23 = 0 := by decide

theorem f_mod23_is_x23_minus_1 : fcoeffs.map (fun a => a % 23) = 22 :: (List.replicate 22 0 ++ [1]) := by decide

theorem hutz_stoll_cutoff :
    (600000000 : Nat) ^ 21 > 2 ^ 23 * 24 * 1938799398 ^ 2 * 594050 ^ 22 * 20 ^ 23 := by decide
theorem sine_bound : 109 * 109 * 25 = 297025 ∧ 2 * 297025 = 594050 := by decide
theorem bottom_rows : 24494 * 24494 ≤ 600000000 ∧ 24495 * 24495 > 600000000 ∧
    34641 * 34641 ≤ 1200000000 ∧ 34642 * 34642 > 1200000000 := by decide
theorem hadamard_row : ((List.range 24).map (fun k => k * k)).foldl (· + ·) 0 = 4324 ∧ 23 * 24 * 47 / 6 = 4324 := by decide
theorem det_cutoff : 3 ^ 19 > 76032571 ∧ 23 ^ 21 > 76032571 ∧ 2 ^ 44 > 76032571 := by decide

def crtPrimes : List Nat :=
  [31, 1000003, 1008001, 1022201, 1028201, 1035301, 1043401, 1055501, 1074701, 1117111, 1123211,
   1126211, 1160611, 100050001, 100161001, 1183811, 1193911, 1163611, 100202057, 100207139, 100208161]
theorem crt_modulus_digits : 10 ^ 132 ≤ crtPrimes.foldl (· * ·) 1 ∧ crtPrimes.foldl (· * ·) 1 < 10 ^ 133 := by decide
theorem crt_checks : 21 * 120 = 2520 ∧ (23 + 1) * (4 + 1) = 120 ∧ 6 * 23 = 138 := by decide

def ordQ : List (Nat × Nat) :=
  [(2, 2), (3, 3), (4, 4), (5, 5), (6, 5), (7, 6), (8, 7), (9, 8), (10, 9), (11, 10), (12, 10), (13, 11),
   (14, 12), (15, 13), (16, 14), (17, 15), (18, 15), (19, 16), (20, 17), (21, 18), (22, 19), (23, 19)]
theorem newton_single_edge : ordQ.all (fun p => decide (23 * p.2 ≥ 19 * p.1)) = true ∧
    ordQ.getLast? = some (23, 19) := by decide
theorem unibranch_delta : (23 - 1) * (19 - 1) / 2 = 198 ∧ 2 * 198 + (23 - 1) = 418 := by decide
theorem adjoint_count : 484 - (2 * 198 + 84) = 4 := by decide
theorem riemann_hurwitz : (2 * 4 - 2 : Int) = 23 * (-2) + 8 + 22 + 22 := by decide
theorem disc_t_order : 2 * 0 + 8 = 8 := by decide
theorem node_pigeonhole : 21 < 22 ∧ 22 < 23 := by decide

theorem quadric_disc_nonsquare_mod31 : (List.range 31).all (fun x => x * x % 31 != 11) = true := by decide
theorem quadric_disc_nonsquare_mod1013 : (List.range 1013).all (fun x => x * x % 1013 != 95) = true := by decide
theorem nielsen_count : 71406720 = 7 * 10200960 := by decide
theorem monodromy_genus : (2 * 4 - 2 : Int) = -2 * 23 + ((23 - 15) + 22 + 22) := by decide
theorem hutz_stoll_epsilon_exponent : 23 - 1 = 22 := by decide
def coprimeB (a p : Nat) : Bool := Nat.gcd a p == 1
theorem ceiling_distinct_bounded :
    [3, 5, 7, 11, 13, 17, 19, 23].all (fun p =>
      (List.range (2 * p + 3)).all (fun a => !coprimeB a p ||
        (List.range p).all (fun j => (List.range p).all (fun j' =>
          j == j' || (a * (j + p) - a * j') % p != 0)))) = true := by decide
