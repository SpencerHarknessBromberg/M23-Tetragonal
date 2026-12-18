// (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
// Provided as is, without warranty of any kind; the authors accept no liability for any use.
use std::fs;
use std::path::PathBuf;

fn mulm(a: u64, b: u64, p: u64) -> u64 { ((a as u128 * b as u128) % p as u128) as u64 }
fn addm(a: u64, b: u64, p: u64) -> u64 { let s = a as u128 + b as u128; (s % p as u128) as u64 }
fn subm(a: u64, b: u64, p: u64) -> u64 { if a >= b { a - b } else { a + (p - b) } }
fn powm(mut a: u64, mut e: u64, p: u64) -> u64 { let mut r = 1u64; a %= p; while e > 0 { if e & 1 == 1 { r = mulm(r, a, p); } a = mulm(a, a, p); e >>= 1; } r }
fn invm(a: u64, p: u64) -> u64 { powm(a, p - 2, p) }

fn is_prime(n: u64) -> bool {
    if n < 2 { return false; }
    for &s in &[2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] { if n % s == 0 { return n == s; } }
    let mut d = n - 1; let mut r = 0; while d % 2 == 0 { d /= 2; r += 1; }
    'w: for &a in &[2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] {
        let mut x = powm(a, d, n);
        if x == 1 || x == n - 1 { continue; }
        for _ in 0..r - 1 { x = mulm(x, x, n); if x == n - 1 { continue 'w; } }
        return false;
    }
    true
}

fn dec_mod(s: &str, p: u64) -> u64 {
    let (neg, digits) = if let Some(r) = s.strip_prefix('-') { (true, r) } else { (false, s.strip_prefix('+').unwrap_or(s)) };
    let mut r = 0u64;
    for c in digits.bytes() { r = addm(mulm(r, 10, p), (c - b'0') as u64, p); }
    if neg { subm(0, r, p) } else { r }
}

#[derive(Clone)]
struct Big { neg: bool, mag: Vec<u32> }
impl Big {
    fn parse(s: &str) -> Big {
        let (neg, d) = if let Some(r) = s.strip_prefix('-') { (true, r) } else { (false, s) };
        let mut b = Big { neg: false, mag: vec![] };
        for c in d.bytes() { b = b.mul_small(10).add(&Big::from_i64((c - b'0') as i64)); }
        b.neg = neg && !b.is_zero(); b
    }
    fn from_i64(x: i64) -> Big { let mut v = x.unsigned_abs(); let mut mag = vec![]; while v > 0 { mag.push(v as u32); v >>= 32; } Big { neg: x < 0, mag } }
    fn is_zero(&self) -> bool { self.mag.is_empty() }
    fn trim(mut self) -> Big { while let Some(&0) = self.mag.last() { self.mag.pop(); } if self.mag.is_empty() { self.neg = false; } self }
    fn cmp_mag(a: &[u32], b: &[u32]) -> std::cmp::Ordering { if a.len() != b.len() { return a.len().cmp(&b.len()); } for i in (0..a.len()).rev() { if a[i] != b[i] { return a[i].cmp(&b[i]); } } std::cmp::Ordering::Equal }
    fn add_mag(a: &[u32], b: &[u32]) -> Vec<u32> { let mut r = vec![]; let mut c = 0u64; for i in 0..a.len().max(b.len()) { let s = c + *a.get(i).unwrap_or(&0) as u64 + *b.get(i).unwrap_or(&0) as u64; r.push(s as u32); c = s >> 32; } if c > 0 { r.push(c as u32); } r }
    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> { let mut r = vec![]; let mut br = 0i64; for i in 0..a.len() { let mut s = a[i] as i64 - br - *b.get(i).unwrap_or(&0) as i64; if s < 0 { s += 1 << 32; br = 1; } else { br = 0; } r.push(s as u32); } r }
    fn add(&self, o: &Big) -> Big {
        if self.neg == o.neg { return Big { neg: self.neg, mag: Big::add_mag(&self.mag, &o.mag) }.trim(); }
        match Big::cmp_mag(&self.mag, &o.mag) {
            std::cmp::Ordering::Less => Big { neg: o.neg, mag: Big::sub_mag(&o.mag, &self.mag) }.trim(),
            _ => Big { neg: self.neg, mag: Big::sub_mag(&self.mag, &o.mag) }.trim(),
        }
    }
    fn mul_small(&self, k: i64) -> Big { let m = k.unsigned_abs(); let mut r = vec![]; let mut c = 0u128; for &x in &self.mag { let s = x as u128 * m as u128 + c; r.push(s as u32); c = s >> 32; } while c > 0 { r.push(c as u32); c >>= 32; } Big { neg: self.neg ^ (k < 0), mag: r }.trim() }
}

fn taylor_shift(c: &[Big], k: i64) -> Vec<Big> {
    let mut a = c.to_vec();
    let n = a.len();
    for i in 0..n { for j in (i..n - 1).rev() { let t = a[j + 1].mul_small(k); a[j] = a[j].add(&t); } }
    a
}

fn json_ints(src: &str, key: &str) -> Vec<String> {
    let start = src.find(&format!("\"{}\"", key)).expect(key);
    let rest = &src[start + key.len() + 2..];
    let open = rest.find('[').unwrap();
    let mut depth = 0; let mut end = 0;
    for (i, ch) in rest[open..].char_indices() { if ch == '[' { depth += 1; } if ch == ']' { depth -= 1; if depth == 0 { end = open + i; break; } } }
    rest[open..end].split(|c: char| !(c.is_ascii_digit() || c == '-')).filter(|s| !s.is_empty() && *s != "-").map(|s| s.to_string()).collect()
}

struct Poly2 { terms: Vec<(String, usize, usize)> }
fn parse_sym(src: &str) -> Poly2 {
    let s = src.replace(" - ", " + -").replace(' ', "");
    let mut terms = vec![];
    for tok in s.split('+').filter(|x| !x.is_empty()) {
        let mut coef = String::from("1"); let mut a = 0; let mut b = 0;
        for f in tok.split('*').collect::<Vec<_>>().join("*").replace("**", "^").split('*') {
            if f.starts_with('t') { a = f.strip_prefix("t^").map(|e| e.parse().unwrap()).unwrap_or(1); }
            else if f.starts_with('v') { b = f.strip_prefix("v^").map(|e| e.parse().unwrap()).unwrap_or(1); }
            else if f.starts_with("-t") { coef = "-1".into(); a = f.strip_prefix("-t^").map(|e| e.parse().unwrap()).unwrap_or(1); }
            else { coef = f.to_string(); }
        }
        terms.push((coef, a, b));
    }
    Poly2 { terms }
}

fn parse_model(src: &str) -> Vec<Vec<(String, usize)>> {
    let mut b = vec![vec![]; 24];
    for line in src.lines() {
        let j: usize = line[2..line.find(']').unwrap()].parse().unwrap();
        let body = &line[line.find(":=").unwrap() + 2..line.rfind(';').unwrap()];
        for tm in body.split(" + ") {
            let tm = tm.trim();
            let close = tm.find(')').unwrap();
            let c = tm[1..close].to_string();
            let rest = &tm[close + 1..];
            let e = if rest.is_empty() { 0 } else if let Some(x) = rest.strip_prefix("*t^") { x.parse().unwrap() } else { 1 };
            b[j].push((c, e));
        }
    }
    b
}

fn eval1(cs: &[(String, usize)], t: u64, p: u64) -> u64 { let mut r = 0; for (c, e) in cs { r = addm(r, mulm(dec_mod(c, p), powm(t, *e as u64, p), p), p); } r }

fn pmul_mod(a: &[u64], b: &[u64], g: &[u64], p: u64) -> Vec<u64> {
    let mut r = vec![0u64; a.len() + b.len() - 1];
    for (i, &x) in a.iter().enumerate() { if x == 0 { continue; } for (j, &y) in b.iter().enumerate() { r[i + j] = addm(r[i + j], mulm(x, y, p), p); } }
    let n = g.len() - 1;
    for i in (n..r.len()).rev() { let c = r[i]; if c == 0 { continue; } for k in 0..=n { r[i - n + k] = subm(r[i - n + k], mulm(c, g[k], p), p); } }
    r.truncate(n); r.resize(n, 0); r
}

fn main() {
    let root: PathBuf = std::env::args().nth(1).map(PathBuf::from).unwrap_or(PathBuf::from("../data"));
    let rd = |f: &str| fs::read_to_string(root.join(f)).expect(f);
    let model = parse_model(&rd("model.txt"));
    let h = [parse_sym(&rd("H1.txt")), parse_sym(&rd("H2.txt"))];
    let rj = rd("R.json"); let rc = json_ints(&rj, "primitive_integer_coeffs");
    let sj = rd("R_sym.json"); let sc = json_ints(&sj, "coefficients_flat_k_major_d_minor");
    let mj = rd("frame_matrix.json"); let mm = json_ints(&mj, "primitive_integer_matrix");
    assert!(rc.len() == 120 && sc.len() == 120 && mm.len() == 4);
    let mut primes = vec![]; let mut n: u64 = (1u64 << 61) - 1;
    while primes.len() < 48 { if is_prime(n) && powm(n - 23 % n, (n - 1) / 2, n) == 1 { primes.push(n); } n -= 2; }
    let (mut ident, mut frame, mut law) = (0, 0, 0);
    for &p in &primes {
        let r: Vec<u64> = rc.iter().map(|x| dec_mod(x, p)).collect();
        let s: Vec<u64> = sc.iter().map(|x| dec_mod(x, p)).collect();
        let (a, b, c, d) = (dec_mod(&mm[0], p), dec_mod(&mm[1], p), dec_mod(&mm[2], p), dec_mod(&mm[3], p));
        for t0 in [3u64, 17, 1001, 123456789, p - 5, p / 3, 2u64.pow(40) + 7, 99991] {
            let q = addm(mulm(t0, t0, p), 23, p); if q == 0 { continue; }
            let mut g = vec![0u64; 24]; g[23] = 1;
            for j in 2..24 { g[23 - j] = mulm(eval1(&model[j], t0, p), powm(q, (j - (5 * j) / 23) as u64, p), p); }
            let qi = invm(q, p);
            let hv: Vec<Vec<u64>> = h.iter().map(|hp| { let mut v = vec![0u64; 23]; for (cf, ea, eb) in &hp.terms { let mut x = mulm(dec_mod(cf, p), powm(t0, *ea as u64, p), p); x = if *eb <= 18 { mulm(x, powm(q, (18 - eb) as u64, p), p) } else { mulm(x, powm(qi, (eb - 18) as u64, p), p) }; v[*eb] = addm(v[*eb], x, p); } v }).collect();
            let mut p1 = vec![vec![0u64; 23]; 24]; let mut p2 = vec![vec![0u64; 23]; 24];
            p1[0][0] = 1; p2[0][0] = 1;
            for k in 1..24 { p1[k] = pmul_mod(&p1[k - 1], &hv[0], &g, p); p2[k] = pmul_mod(&p2[k - 1], &hv[1], &g, p); }
            let mut tot = vec![0u64; 23];
            for k in 0..24 { let mut ak = 0; for dd in 0..5 { ak = addm(ak, mulm(r[5 * k + dd], powm(t0, dd as u64, p), p), p); } if ak == 0 { continue; } let prod = pmul_mod(&p1[k], &p2[23 - k], &g, p); for i in 0..23 { tot[i] = addm(tot[i], mulm(ak, prod[i], p), p); } }
            assert!(tot.iter().all(|&x| x == 0), "identity fails p={} t={}", p, t0);
            ident += 1;
        }
        let mut w = vec![vec![0u64; 24]; 5];
        let mut pa = vec![vec![1u64]]; let mut pb = vec![vec![1u64]];
        let lin_a = [a, subm(0, c, p)]; let lin_b = [subm(0, b, p), d];
        for k in 1..24 { let mut x = vec![0u64; k + 1]; let mut y = vec![0u64; k + 1]; for i in 0..k { for j in 0..2 { x[i + j] = addm(x[i + j], mulm(pa[k - 1][i], lin_a[j], p), p); y[i + j] = addm(y[i + j], mulm(pb[k - 1][i], lin_b[j], p), p); } } pa.push(x); pb.push(y); }
        for k in 0..24 { for i in 0..=k { for j in 0..=(23 - k) { let cf = mulm(pb[k][i], pa[23 - k][j], p); for dd in 0..5 { w[dd][i + j] = addm(w[dd][i + j], mulm(r[5 * k + dd], cf, p), p); } } } }
        let idx = (0..120).find(|&i| s[i] != 0).unwrap();
        let lam = mulm(w[idx % 5][idx / 5], invm(s[idx], p), p);
        for kk in 0..24 { for dd in 0..5 { assert_eq!(w[dd][kk], mulm(lam, s[5 * kk + dd], p), "frame p={}", p); } }
        frame += 1;
        let sq = { let mut x = 0u64; let e = powm(subm(0, 23, p), (p + 1) / 4, p); if p % 4 == 3 { x = e; } x };
        if sq != 0 && mulm(sq, sq, p) == subm(0, 23, p) {
            for t0 in [sq, subm(0, sq, p)] {
                let mut col = vec![0u64; 24];
                for kk in 0..24 { let mut x = 0; for dd in 0..5 { x = addm(x, mulm(s[5 * kk + dd], powm(t0, dd as u64, p), p), p); } col[kk] = x; }
                let r0 = invm(t0, p); let lead = col[23];
                for kk in 0..24 { let mut bin = 1u128; for i in 0..kk { bin = bin * (23 - i) as u128 / (i + 1) as u128; } let expct = mulm(mulm(lead, (bin % p as u128) as u64, p), powm(subm(0, r0, p), (23 - kk) as u64, p), p); assert_eq!(col[kk], expct, "law p={}", p); }
                law += 1;
            }
        }
    }
    println!("RUST_IDENTITY: R(t,H1/H2)=0 modulo G at {} (prime, t) pairs over {} primes near 2^61: PASS", ident, primes.len());
    println!("RUST_FRAME: R_sym equals the transformed R projectively modulo all {} primes: PASS", frame);
    println!("RUST_TWO_POINT_LAW: R_sym(t,W) = lead*(W - 1/t)^23 at t^2=-23 in {} cases: PASS", law);
    let f: Vec<Big> = ["1243077066","-11217790920","38754121124","-67357061907","63691532334","-26037806834","-5728074376","9451874955","-2463757240","83587888","-436105484","320807726","-71999476","17344116","-9392096","2223732","-361974","127420","-21620","1679","-598","46","0","1"].iter().map(|s| Big::parse(s)).collect();
    let height = |v: &[Big]| -> Vec<u32> { let mut m: Vec<u32> = vec![]; for x in v { if Big::cmp_mag(&x.mag, &m) == std::cmp::Ordering::Greater { m = x.mag.clone(); } } m };
    let g = taylor_shift(&f, 1); let b = height(&g);
    assert_eq!(b, Big::parse("1938799398").mag);
    let mut best = 0; let mut ties = 0;
    for k in -104i64..=104 { let hk = height(&taylor_shift(&f, k)); match Big::cmp_mag(&hk, &b) { std::cmp::Ordering::Less => panic!("lower height at {}", k), std::cmp::Ordering::Equal => { best = k; ties += 1; } _ => {} } }
    assert!(best == 1 && ties == 1);
    let c3 = |k: i64| -> i128 { 1771 * (k as i128).pow(3) + 966 * k as i128 - 598 };
    assert!(c3(104) > 1938799398 && c3(-104) < -1938799398);
    println!("RUST_TRANSLATE: g = f(x+1) uniquely minimizes height over k in [-104,104]; cubic coefficient exceeds B beyond: PASS");
    println!("M23_RUST_PASS");
}
