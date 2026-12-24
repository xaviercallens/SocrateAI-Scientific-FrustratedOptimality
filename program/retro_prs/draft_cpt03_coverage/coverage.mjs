// CP-T03 sample coverage: exact measurements. Reads computations/CP-T03/check.js, never writes to it.
// Run from the repository root:  node research/independent/cp-t03-sample-coverage/coverage.mjs > research/independent/cp-t03-sample-coverage/coverage.json
// Part A: the checker's own sampling line (line 23, copied literally and compared) evaluated, then measured in BigInt.
// Part B: lines 3-57 of check.js (helpers and the loop over M) run unchanged except for five declared textual hooks,
//         with ok() recording instead of throwing, so that distinct cases per assertion can be counted.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const PATH = "computations/CP-T03/check.js";
const srcText = readFileSync(PATH, "utf8"), src = srcText.split("\n");
const gitBlob = createHash("sha1").update(`blob ${Buffer.byteLength(srcText)}\0`).update(srcText).digest("hex");
const need = (c, m) => { if (!c) throw new Error("coverage.mjs precondition failed: " + m); };
need(gitBlob === "0935298812f95424d2de3211532bff439eba15a7", "check.js is not the audited blob");
const LINE23 = "    else for(let j=0;j<3200;j++)ts.push([mod(17*j*j+3*j+1,M),mod(13*j*j+9*j+2,M),mod(31*j+7,M)]);";
need(src[22] === LINE23, "line 23 is not the sampling line");
const modN = (a, n) => ((a % n) + n) % n;                                    // same text as check.js line 4
const quadSample = (M) => { const mod = modN, ts = []; if (false) {}
  else for(let j=0;j<3200;j++)ts.push([mod(17*j*j+3*j+1,M),mod(13*j*j+9*j+2,M),mod(31*j+7,M)]);   // literal copy of line 23 (after "else")
  return ts; };
const fullSample = (M) => { const ts = []; for (let x = 0; x < M; x++) for (let y = 0; y < M; y++) for (let z = 0; z < M; z++) ts.push([x, y, z]); return ts; };

// ---------- Part A, BigInt ----------
const bmod = (a, n) => ((a % n) + n) % n;
const binv = (a, n) => { for (let i = 1n; i < n; i++) if (bmod(a * i, n) === 1n) return i; throw new Error("inverse"); };
const v5 = (x) => { if (x === 0n) return "inf"; let e = 0; while (x % 5n === 0n) { x /= 5n; e++; } return String(e); };
const hist = (arr) => { const h = {}; for (const k of arr) h[k] = (h[k] || 0) + 1; return Object.fromEntries(Object.entries(h).sort()); };
function measure(Mn, tsN) {
  const M = BigInt(Mn), ts = tsN.map(t => t.map(BigInt));
  const a = bmod(-502n * binv(286n, M), M), b = bmod(-477n * binv(286n, M), M);
  const top = (t, N) => [bmod(t[0] + a * t[2], N), bmod(t[1] + b * t[2], N)];
  const carry = (t, N) => { const B = top(t, N); return [(t[0] + a * t[2] - B[0]) / N, (t[1] + b * t[2] - B[1]) / N]; };
  const mult = new Map(); for (const t of ts) { const k = t.join(","); mult.set(k, (mult.get(k) || 0) + 1); }
  const distinct = [...mult.keys()].map(k => k.split(",").map(BigInt));
  const size = (f) => new Set(distinct.map(t => String(f(t)))).size;
  const levels = []; for (let L = 1n; L <= M; L *= 5n) levels.push(L);
  const perLevel = {};
  for (const L of levels) { const s = (t) => t.map(x => bmod(x, L));
    perLevel[String(L)] = { distinct_residues_s: size(s), distinct_top_s_L: size(t => top(s(t), L)), distinct_carry_s_L: size(t => carry(s(t), L)),
      distinct_h: size(t => t.map((x, i) => (x - s(t)[i]) / L)) }; }
  const cM = distinct.map(t => carry(t, M)); const maxCarry = [bmod(0n,1n), 0n].map((_, i) => ((M - 1n) + (i ? b : a) * (M - 1n)) / M);
  const zeroMod = {}; for (let k = 1, q = 5n; q <= M; q *= 5n, k++) zeroMod["5^" + k] = [0, 1, 2].map(i => distinct.filter(t => t[i] % q === 0n).length);
  return { M: Mn, a: String(a), b: String(b), draws: ts.length, distinct_triples: distinct.length, space: String(M ** 3n),
    multiplicity_min: Math.min(...mult.values()), multiplicity_max: Math.max(...mult.values()),
    distinct_per_coordinate: [0, 1, 2].map(i => size(t => t[i])), distinct_per_pair: { "01": size(t => [t[0], t[1]]), "02": size(t => [t[0], t[2]]), "12": size(t => [t[1], t[2]]) },
    distinct_top_t_M: size(t => top(t, M)), top_space: String(M * M), distinct_carry_t_M: size(t => carry(t, M)),
    per_level_L: perLevel,
    valuation5_of_coordinates: [0, 1, 2].map(i => hist(distinct.map(t => v5(t[i])))),
    valuation5_of_t0_plus_a_t2: hist(distinct.map(t => v5(t[0] + a * t[2]))), valuation5_of_t1_plus_b_t2: hist(distinct.map(t => v5(t[1] + b * t[2]))),
    edge: { zero_triple_present: mult.has("0,0,0"), triples_with_zero_coordinate: [0, 1, 2].map(i => distinct.filter(t => t[i] === 0n).length),
      triples_with_coordinate_divisible_by: zeroMod,
      carry_t_M_component_min: [0, 1].map(i => String(cM.map(c => c[i]).reduce((x, y) => x < y ? x : y))), carry_t_M_component_max: [0, 1].map(i => String(cM.map(c => c[i]).reduce((x, y) => x > y ? x : y))),
      carry_t_M_largest_possible: maxCarry.map(String), zero_carry_present: cM.some(c => c[0] === 0n && c[1] === 0n),
      largest_possible_carry_present: [0, 1].map(i => cM.some(c => c[i] === maxCarry[i])) } };
}
const periodic = (M) => { const ts = quadSample(M); return ts.every((t, j) => String(t) === String(ts[j % M])); };

// ---------- Part B, the checker's own lines with recording ----------
need(src[2].includes('const ok=(x,m)=>{if(!x)throw Error(m||"check")};') && src[13].includes("for(const M of [5,25,125,625]){") && src[57].includes("Independent integer determinant"), "block boundaries moved");
const T_LOOP = ["monic target", "grade", "top precision", "unit precision", "transfer monomial"];
function survey(MS, FULL, SAMPLE, edit) {
  let block = src.slice(2, 57).join("\n");
  const hook = (o, n, count) => { need(block.split(o).length - 1 === count, "hook anchor count for " + o.slice(0, 30)); block = block.split(o).join(n); };
  if (edit) { need(block.split(edit[0]).length - 1 === 1, "edit anchor " + edit[0].slice(0, 30)); block = block.replace(edit[0], edit[1]); }
  hook('const ok=(x,m)=>{if(!x)throw Error(m||"check")};', "const ok=(x,m)=>REC(x,m);", 1);
  hook("for(const M of [5,25,125,625]){", "for(const M of MS){CTX.M=M;", 1);
  hook("for(const t of ts){", "for(const t of ts){CTX.t=t;", 2);
  hook("if(M<=25)", "if(FULL(M))", 3);
  hook(LINE23, "    else ts=SAMPLE(M);", 1);
  const stats = {}, CTX = { M: 0, t: null };
  const REC = (x, m) => { const s = ((stats[CTX.M] ||= {})[m] ||= { calls: 0, failed_calls: 0, cases: new Set(), failing: new Set() });
    const key = T_LOOP.includes(m) ? String(CTX.t) : "(not per triple)"; s.calls++; s.cases.add(key); if (!x) { s.failed_calls++; s.failing.add(key); } };
  try { new Function("REC", "MS", "CTX", "FULL", "SAMPLE", block)(REC, MS, CTX, FULL, SAMPLE); } catch (e) { return { process_error: String(e).slice(0, 120) }; }
  const out = {}; for (const M of Object.keys(stats)) { out[M] = {}; for (const [m, s] of Object.entries(stats[M]))
    out[M][m] = { calls: s.calls, distinct_cases: T_LOOP.includes(m) ? s.cases.size : null, failed_calls: s.failed_calls, distinct_failing_cases: T_LOOP.includes(m) ? s.failing.size : null }; }
  return out;
}
const asChecker = (M) => M <= 25;
const allTrue = (r) => !r.process_error && Object.values(r).every(pm => Object.values(pm).every(s => s.failed_calls === 0));
const lcg = (M) => { const m = BigInt(M) ** 3n, A = 39596n, C = 12347n; let x = 2026n; const ts = [];   // Hull-Dobell: C prime to 5, A = 1 mod 5 => full period 5^(3k)
  for (let j = 0; j < 3200; j++) { x = (A * x + C) % m; ts.push([Number(x % BigInt(M)), Number((x / BigInt(M)) % BigInt(M)), Number(x / BigInt(M * M))]); } return ts; };
const strat = (M) => { const V = [...new Set([0, 1, 2, 3, 4, 5, 10, 25, 50, 125, M - 25, M - 5, M - 2, M - 1].filter(v => v >= 0 && v < M))]; const ts = [];
  for (const x of V) for (const y of V) for (const z of V) ts.push([x, y, z]); return ts; };
const zero = () => Array.from({ length: 3200 }, () => [0, 0, 0]);
const EDITS = [   // the 15 single edits of PR #76 that were caught by an assertion
  ["valuation relation 10->11", "ok((10*a+4*b-2)%M===0", "ok((11*a+4*b-2)%M===0"], ["valuation relation -2->-3", "ok((10*a+4*b-2)%M===0", "ok((10*a+4*b-3)%M===0"],
  ["grading vector Ds 2->3", "Ds=[10,4,2]", "Ds=[10,4,3]"], ["unit u3 third entry -M -> -M+1", "us=[e1,e2,[a,b,-M]]", "us=[e1,e2,[a,b,-M+1]]"],
  ["top() swaps a and b", "const top=(t,N)=>[mod(t[0]+a*t[2],N),mod(t[1]+b*t[2],N)]", "const top=(t,N)=>[mod(t[0]+b*t[2],N),mod(t[1]+a*t[2],N)]"],
  ["c() shifts last entry by 1", "return [-h[0],-h[1],(M/N)*t[2]]", "return [-h[0],-h[1],(M/N)*t[2]+1]"], ["c() drops a sign", "return [-h[0],-h[1],(M/N)*t[2]]", "return [h[0],-h[1],(M/N)*t[2]]"],
  ["fiber count M*M*L -> M*M*L+1", "ok(counts.size===M*M*L", "ok(counts.size===M*M*L+1"],
  ["Bareiss minus -> plus", null], ["cotangent e = a-t -> a-t+1", null], ["depth ceil -> floor", null], ["Bockstein R uses G instead of G-1", null],
  ["centre digit bound 2|c|<=B -> <B", null], ["weighted norm C2 max -> min", null], ["square family gcd 2 -> 1", null] ];
const base = survey([5, 25, 125, 625], asChecker, quadSample, null);
const sensitivity = EDITS.map(([name, o, n]) => { if (o === null) return { edit: name, in_block: false, note: "the edited line is outside lines 3-57: its assertion does not depend on the sample" };
  const r = survey([5, 25, 125, 625], asChecker, quadSample, [o, n]); const per = {};
  for (const M of Object.keys(r)) for (const [m, s] of Object.entries(r[M])) if (s.failed_calls) (per[M] ||= {})[m] = s.distinct_failing_cases === null ? "fails (not per triple)" : `${s.distinct_failing_cases} of ${base[M][m].distinct_cases} distinct triples`;
  return { edit: name, in_block: true, failing: per }; });
const pos = survey([25], (M) => false, quadSample, null), ref25 = { 25: base[25] };
const result = {
  audited_blob: gitBlob, node: process.version, sampling_line_23: LINE23.trim(),
  periodicity_t_j_equals_t_j_mod_M: { 125: periodic(125), 625: periodic(625) },
  coverage_original_sample: { 125: measure(125, quadSample(125)), 625: measure(625, quadSample(625)) },
  coverage_reference_full_enumeration: { 5: measure(5, fullSample(5)), 25: measure(25, fullSample(25)) },
  assertions_original_run: base, all_assertions_true_original_run: allTrue(base),
  control_positive_M25_quadratic_sample: { coverage: measure(25, quadSample(25)), assertions: pos, all_true: allTrue(pos),
    assertions_only_reached_by_full_enumeration: Object.keys(ref25[25]).filter(m => !(m in (pos[25] || {}))), assertions_only_reached_by_sample_branch: Object.keys(pos[25] || {}).filter(m => !(m in ref25[25])) },
  control_negative_3200_zero_triples: (() => { const r = survey([5, 25, 125, 625], asChecker, zero, null);
    return { all_true: allTrue(r), calls_identical_to_original_run: JSON.stringify(Object.fromEntries(Object.entries(r).map(([M, v]) => [M, Object.fromEntries(Object.entries(v).map(([m, s]) => [m, s.calls]))]))) ===
      JSON.stringify(Object.fromEntries(Object.entries(base).map(([M, v]) => [M, Object.fromEntries(Object.entries(v).map(([m, s]) => [m, s.calls]))]))), distinct_cases_M125_M625: [r[125]["monic target"].distinct_cases, r[625]["monic target"].distinct_cases] }; })(),
  sensitivity_of_the_PR76_edits: sensitivity,
  comparison_samples: Object.fromEntries([["full_period_lcg_A39596_C12347_seed2026", lcg], ["stratified_grid", strat]].map(([name, f]) => { const r = survey([125, 625], asChecker, f, null);
    return [name, { all_assertions_true: allTrue(r), assertions: r, coverage: { 125: measure(125, f(125)), 625: measure(625, f(625)) } }]; })),
};
console.log(JSON.stringify(result, null, 1));
// Exit status: non-zero if one of the expected outcomes of this file does not hold (the JSON above is still printed).
const c125 = result.coverage_original_sample[125], c625 = result.coverage_original_sample[625];
const expected = [
  ["every assertion true in the original run", result.all_assertions_true_original_run],
  ["positive control true", result.control_positive_M25_quadratic_sample.all_true],
  ["zero-triple run true with identical call counts", result.control_negative_3200_zero_triples.all_true && result.control_negative_3200_zero_triples.calls_identical_to_original_run],
  ["comparison samples true", Object.values(result.comparison_samples).every(v => v.all_assertions_true)],
  ["every in-block edit changes at least one assertion", sensitivity.every(e => !e.in_block || Object.keys(e.failing).length > 0)],
  ["distinct triples equal M", c125.distinct_triples === 125 && c625.distinct_triples === 625],
];
for (const [name, good] of expected) if (!good) { console.error("coverage.mjs: expected outcome does not hold: " + name); process.exitCode = 1; }
