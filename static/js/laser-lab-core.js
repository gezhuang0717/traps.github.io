/* Laser laboratory: hyperfine spectra for collinear laser spectroscopy, resolved-sideband cooling of a trapped ion,
   and sympathetic cooling in a two-ion crystal. Pure functions, no page access. */
(root => {
  'use strict';
  const C = 299792458, H = 6.62607015e-34, HBAR = H / (2 * Math.PI), KB = 1.380649e-23, E = 1.602176634e-19, U = 1.66053906892e-27, ME_U = 5.485799090441e-4, U_EV = 931494103.72, FWHM = 2 * Math.sqrt(2 * Math.LN2), COULOMB = 8.9875517862e9;
  const need = (ok, what) => { if (!ok) throw new RangeError(what); };
  const fact = n => { let v = 1; for (let i = 2; i <= n; i++) v *= i; return v; };
  // Wigner 6j symbol by the Racah formula; arguments are integers or half-integers.
  function sixJ(a, b, c, d, e, f) {
    const tri = (x, y, z) => { const p = x + y - z, q = x - y + z, r = -x + y + z; return p < -1e-9 || q < -1e-9 || r < -1e-9 || Math.abs((x + y + z) % 1) > 1e-9 ? 0 : Math.sqrt(fact(p) * fact(q) * fact(r) / fact(x + y + z + 1)); };
    const t = tri(a, b, c) * tri(a, e, f) * tri(d, b, f) * tri(d, e, c); if (!t) return 0;
    let sum = 0; for (let k = Math.max(a + b + c, a + e + f, d + b + f, d + e + c); k <= Math.min(a + b + d + e, b + c + e + f, a + c + d + f) + 1e-9; k++) sum += (k % 2 ? -1 : 1) * fact(k + 1) / (fact(k - a - b - c) * fact(k - a - e - f) * fact(k - d - b - f) * fact(k - d - e - c) * fact(a + b + d + e - k) * fact(b + c + e + f - k) * fact(a + c + d + f - k));
    return t * sum;
  }
  function levels(I, J, A, B) {
    const out = []; for (let F = Math.abs(I - J); F <= I + J + 1e-9; F++) {
      const K = F * (F + 1) - I * (I + 1) - J * (J + 1); let e = A * K / 2;
      if (I >= 1 && J >= 1) e += B * (0.75 * K * (K + 1) - I * (I + 1) * J * (J + 1)) / (2 * I * (2 * I - 1) * J * (2 * J - 1)); out.push({F, e});
    } return out;
  }
  // Electric-dipole hyperfine lines with weak-field (Racah) intensities, normalised to a sum of one. x is relative to the reference centroid.
  function lines({I, Jl, Ju, Al = 0, Bl = 0, Au = 0, Bu = 0, centroid = 0}) {
    need([I, Jl, Ju].every(x => x >= 0 && Math.abs(2 * x - Math.round(2 * x)) < 1e-9) && Math.abs(Jl - Ju) <= 1 && Jl + Ju >= 1, 'spin');
    const out = [], lower = levels(I, Jl, Al, Bl), upper = levels(I, Ju, Au, Bu);
    for (const l of lower) for (const u of upper) { if (Math.abs(l.F - u.F) > 1 || l.F + u.F < 1) continue; const s = (2 * l.F + 1) * (2 * u.F + 1) * sixJ(Jl, l.F, I, u.F, Ju, 1) ** 2 / (2 * I + 1); if (s > 1e-12) out.push({Fl: l.F, Fu: u.F, x: centroid + u.e - l.e, s}); }
    const sum = out.reduce((a, b) => a + b.s, 0); return out.map(o => ({...o, s: o.s / sum}));
  }
  // Voigt profile of unit area (Humlicek 1982, relative error about 1e-4). g and l are the Gaussian and Lorentzian FWHM.
  function voigt(dx, g, l) {
    if (!(g > 0)) return l / 2 / Math.PI / (dx * dx + l * l / 4);
    const s = g / FWHM, x = dx / (s * Math.SQRT2), y = Math.max(1e-6, l / 2 / (s * Math.SQRT2)), S = Math.abs(x) + y, mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], div = (a, b) => { const n = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / n, (a[1] * b[0] - a[0] * b[1]) / n]; };
    const poly = (t, c) => c.reduceRight((acc, k) => { const m = mul(acc, t); return [m[0] + k, m[1]]; }, [0, 0]), T = [y, -x], u = mul(T, T); let w;
    if (S >= 15) w = div([T[0] * 0.5641896, T[1] * 0.5641896], [0.5 + u[0], u[1]]);
    else if (S >= 5.5) w = div(mul(T, [1.410474 + u[0] * 0.5641896, u[1] * 0.5641896]), poly(u, [0.75, 3, 1]));
    else if (y >= 0.195 * Math.abs(x) - 0.176) w = div(poly(T, [16.4955, 20.20933, 11.96482, 3.778987, 0.5642236]), poly(T, [16.4955, 38.82363, 39.27121, 21.69274, 6.699398, 1]));
    else return faddeevaSeries(x, y) / (s * Math.sqrt(2 * Math.PI)); // close to the real axis
    return w[0] / (s * Math.sqrt(2 * Math.PI));
  }
  // Real part of the Faddeeva function close to the real axis: exp(-x²) plus the Dawson term (Rybicki sampling), first orders in y.
  function faddeevaSeries(x, y) {
    const h = 0.4, dawson = v => { const n0 = 2 * Math.round(0.5 * v / h), xp = v - n0 * h; let sum = 0; for (let n = -25; n <= 25; n += 2) sum += Math.exp(-((xp - n * h) ** 2)) / (n + n0); return sum / Math.sqrt(Math.PI); };
    // w(x + iy) expanded around y = 0 with w' = -2 z w + 2i/sqrt(pi); derivatives along y.
    const c = 2 / Math.sqrt(Math.PI); const k = [[Math.exp(-x * x), c * dawson(x)]]; let out = k[0][0], term = 1;
    for (let n = 0; n < 24; n++) { const a = k[n], b = n ? k[n - 1] : [0, 0], zero = n === 0 ? c : 0, d = [-2 * x * a[0] - 2 * n * b[0], -2 * x * a[1] - 2 * n * b[1] + zero]; k.push(d); term *= y / (n + 1); const p = (n + 1) % 4, re = p === 0 ? d[0] : p === 1 ? -d[1] : p === 2 ? -d[0] : d[1]; out += re * term; }
    return out;
  }
  const spectrum = (list, g, l) => x => list.reduce((a, o) => a + o.s * voigt(x - o.x, g, l), 0);
  // Doppler tuning of a fast beam. The laser is fixed at the frequency that is resonant with the reference centroid at voltage volt.
  function beam({nuTHz, massU, q = 1, volt, anti = false}) {
    need(nuTHz > 0 && massU > 0 && q >= 1 && volt > 0, 'beam'); const rest = massU * U_EV, shift = v => { const g = 1 + q * v / rest, b = Math.sqrt(1 - 1 / (g * g)); return Math.sqrt((1 + (anti ? b : -b)) / (1 - (anti ? b : -b))); };
    const at0 = shift(volt), lab = nuTHz / at0, slope = nuTHz * 1e6 * q / Math.sqrt(2 * q * volt * rest) * (anti ? 1 : -1);
    const toVolt = x => { const D = (nuTHz + x * 1e-6) / lab, b = (D * D - 1) / (D * D + 1) * (anti ? 1 : -1); return b <= 0 ? NaN : (1 / Math.sqrt(1 - b * b) - 1) * rest / q; };
    return {labTHz: lab, slope, toVolt, toMHz: v => (lab * shift(v) - nuTHz) * 1e6, beta: Math.sqrt(1 - 1 / (1 + q * volt / rest) ** 2)};
  }
  // Gaussian FWHM (MHz) left from an energy spread dE (FWHM, eV) after acceleration; and that of a gas at temperature T.
  const beamWidth = (nuTHz, massU, q, volt, dE) => nuTHz * 1e6 * dE / Math.sqrt(2 * q * volt * massU * U_EV);
  const gasWidth = (nuTHz, massU, T) => nuTHz * 1e6 * FWHM * Math.sqrt(KB * T / (massU * U)) / C;
  // Shift of isotope (m) against the reference (m0) in MHz: K in GHz u, F in MHz/fm², dr2 in fm².
  const isotopeShift = ({K, F, m, m0, dr2}) => K * 1000 * (m - m0) / (m * m0) + F * dr2;
  const radiusChange = ({K, F, m, m0, shift}) => (shift - K * 1000 * (m - m0) / (m * m0)) / F;
  function solve(A, b) { const n = b.length, M = A.map((r, i) => [...r, b[i]]); for (let i = 0; i < n; i++) { let p = i; for (let j = i + 1; j < n; j++) if (Math.abs(M[j][i]) > Math.abs(M[p][i])) p = j; if (!(Math.abs(M[p][i]) > 1e-300)) return null; [M[i], M[p]] = [M[p], M[i]]; for (let j = 0; j < n; j++) if (j !== i) { const f = M[j][i] / M[i][i]; for (let k = i; k <= n; k++) M[j][k] -= f * M[i][k]; } } return M.map((r, i) => r[n] / r[i]); }
  // Poisson maximum-likelihood fit by damped Fisher scoring; model(p) returns the expected counts, steps the derivative steps.
  function fitCounts(counts, model, start, steps, low = []) {
    const fix = v => v.map((x, i) => (low[i] !== undefined ? Math.max(low[i], x) : x)), dev = mu => mu.reduce((a, m, i) => a + 2 * (m - counts[i] + (counts[i] ? counts[i] * Math.log(counts[i] / m) : 0)), 0), safe = p => model(p).map(m => Math.max(1e-9, m));
    let p = fix(start), mu = safe(p), d = dev(mu), lam = 1e-3, done = false, Fm;
    const normal = () => { const J = p.map((v, i) => { const a = [...p], b = [...p]; a[i] += steps[i]; b[i] -= steps[i]; const u = safe(a), l = safe(b); return u.map((x, k) => (x - l[k]) / (2 * steps[i])); }); Fm = J.map(a => J.map(b => a.reduce((s, x, k) => s + x * b[k] / mu[k], 0))); return J.map(a => a.reduce((s, x, k) => s + x * (counts[k] / mu[k] - 1), 0)); };
    for (let it = 0; it < 80 && !done; it++) {
      const g = normal(), full = solve(Fm, g), left = full ? full.reduce((a, x, i) => a + x * g[i], 0) : Infinity; if (left < 1e-4) { done = true; break; } // left: squared distance to the optimum in standard deviations
      let moved = false; for (let k = 0; k < 14; k++) { const s = solve(Fm.map((r, i) => r.map((x, j) => (i === j ? x * (1 + lam) + 1e-12 : x))), g); if (!s) { lam *= 10; continue; } const q = fix(p.map((x, i) => x + s[i])), m = safe(q), e = dev(m); if (e <= d) { p = q; mu = m; moved = true; const small = d - e < 1e-7; d = e; lam = Math.max(1e-9, lam / 10); if (small) done = true; break; } lam *= 10; }
      if (!moved) { done = left < 0.01; break; } // the profile approximation limits the last digits
    }
    normal(); const cov = p.map((_, i) => solve(Fm, p.map((_, j) => (i === j ? 1 : 0)))); let chi2 = 0, ndf = -p.length, n = 0, m = 0; counts.forEach((c, i) => { n += c; m += mu[i]; if (m >= 5) { chi2 += (n - m) ** 2 / m; ndf++; n = m = 0; } });
    return {p, e: p.map((_, i) => (cov[i] && cov[i][i] > 0 ? Math.sqrt(cov[i][i]) : NaN)), mu, chi2, ndf, done};
  }
  // ---- cooling of one trapped ion to the motional ground state (Lamb-Dicke limit, low excitation) ----
  // W(D) is the photon scattering rate at detuning D. alpha is the mean square projection of the emitted photon on the axis.
  function sideband({massU, lambdaNm, gammaMHz, trapMHz, detuningMHz, s, angleDeg = 0, alpha = 0.4}) {
    need(massU > 0 && lambdaNm > 0 && gammaMHz > 0 && trapMHz > 0 && s > 0, 'sideband');
    const w = 2 * Math.PI * trapMHz * 1e6, G = 2 * Math.PI * gammaMHz * 1e6, k = 2 * Math.PI / (lambdaNm * 1e-9), x0 = Math.sqrt(HBAR / (2 * massU * U * w)), etaK = k * x0, eta = etaK * Math.abs(Math.cos(angleDeg * Math.PI / 180));
    const W = D => G / 2 * s / (1 + s + (2 * D / gammaMHz) ** 2), Am = eta * eta * W(detuningMHz + trapMHz) + alpha * etaK * etaK * W(detuningMHz), Ap = eta * eta * W(detuningMHz - trapMHz) + alpha * etaK * etaK * W(detuningMHz), rate = Am - Ap;
    return {eta, x0, Am, Ap, rate, n: rate > 0 ? Ap / rate : Infinity, recoilHz: H / (2 * massU * U * (lambdaNm * 1e-9) ** 2), limit: (gammaMHz / (2 * trapMHz)) ** 2 * (alpha + 0.25), W};
  }
  const nAt = (r, n0, t) => (r.rate > 0 ? r.n + (n0 - r.n) * Math.exp(-r.rate * t) : r.rate === 0 ? n0 + r.Ap * t : (n0 + r.Ap / -r.rate) * Math.exp(-r.rate * t) - r.Ap / -r.rate);
  const thermal = (n, size) => Array.from({length: size}, (_, i) => (n > 0 ? Math.exp(i * Math.log(n / (n + 1))) / (n + 1) : i ? 0 : 1));
  const temperature = (n, trapMHz) => (n > 0 ? H * trapMHz * 1e6 / (KB * Math.log(1 + 1 / n)) : 0);
  const dopplerK = gammaMHz => H * gammaMHz * 1e6 / (2 * KB), recoilK = (massU, lambdaNm) => (H / (lambdaNm * 1e-9)) ** 2 / (massU * U * KB);
  // ---- axial modes of two ions in one harmonic trap: ion 1 is laser cooled, ion 2 is not. trapMHz is the axial frequency of ion 1 alone. ----
  function twoIons({m1, q1 = 1, m2, q2 = 1, trapMHz}) {
    need(m1 > 0 && m2 > 0 && q1 > 0 && q2 > 0 && trapMHz > 0, 'ions'); const w = 2 * Math.PI * trapMHz * 1e6, k0 = m1 * U * w * w / q1, c = 2 * q1 * q2 / (q1 + q2);
    const a = k0 * (q1 + c) / (m1 * U), b = k0 * (q2 + c) / (m2 * U), off = -k0 * c / (U * Math.sqrt(m1 * m2)), mid = (a + b) / 2, half = Math.hypot((a - b) / 2, off), d = Math.cbrt(COULOMB * E * E * (q1 + q2) / k0);
    const mode = l => { const v1 = off, v2 = l - a, n = Math.hypot(v1, v2) || 1; return {MHz: Math.sqrt(l) / (2 * Math.PI * 1e6), b1: v1 / n, b2: v2 / n, part: (v1 / n) ** 2}; };
    return {low: mode(mid - half), high: mode(mid + half), distance: d, z1: -d * q2 / (q1 + q2), z2: d * q1 / (q1 + q2)};
  }
  const api = Object.freeze({C, H, KB, U, ME_U, sixJ, levels, lines, voigt, spectrum, beam, beamWidth, gasWidth, isotopeShift, radiusChange, fitCounts, sideband, nAt, thermal, temperature, dopplerK, recoilK, twoIons});
  if (typeof module === 'object' && module.exports) module.exports = api; else root.TrapsLaserLab = api;
})(typeof window === 'undefined' ? globalThis : window);
