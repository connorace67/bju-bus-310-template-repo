// Builds the BUS 310 final presentation as an editable .pptx.
// Every chart and table is native PowerPoint, filled from the analysis outputs in data/.
// Usage: node build_deck.js <repo_root> <out.pptx> [main|appendix|all]
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = process.argv[2];
const OUT = process.argv[3];
const DATA = path.join(ROOT, "data");
const R = JSON.parse(fs.readFileSync(path.join(DATA, "results.json"), "utf8"));

function csv(name) {
  const lines = fs.readFileSync(path.join(DATA, name), "utf8").trim().split(/\r?\n/);
  const split = (l) => { const out = []; let cur = "", q = false;
    for (const ch of l) { if (ch === '"') q = !q; else if (ch === "," && !q) { out.push(cur); cur = ""; } else cur += ch; }
    out.push(cur); return out; };
  const head = split(lines[0]);
  return lines.slice(1).map((l) => { const v = split(l); const o = {}; head.forEach((h, i) => (o[h] = v[i])); return o; });
}
const money0 = (x) => "$" + Math.round(+x).toLocaleString("en-US");
const money2 = (x) => "$" + (+x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const num2c = (x) => (+x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const signed0 = (x) => (+x < 0 ? "−$" : "+$") + Math.round(Math.abs(+x)).toLocaleString("en-US");
const int = (x) => Math.round(+x).toLocaleString("en-US");
const pct1 = (x) => (100 * +x).toFixed(1) + "%";
const num = (x, d) => (+x).toFixed(d);
const pfmt = (p) => (+p < 0.001 ? "< 0.001" : (+p).toFixed(3));

const CITY = { "Chicago": "257DE0", "Houston": "F47230", "Los Angeles": "00B894", "New York": "F2A600" };
const THEME = {
  name: "RideShare City Revenue",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B1F2A", lt1: "FFFFFF", dk2: "14213D", lt2: "F2F4F8",
    accent1: "E8641E", accent2: "2F6FDB", accent3: "00A383", accent4: "E0A100", accent5: "6A4CE2", accent6: "D9578F",
    hlink: "2F6FDB", folHlink: "6A4CE2",
  },
};
const HEX = { ink: "1B1F2A", navy: "14213D", muted: "5B6170", grid: "E3E6EC", tint: "F2F4F8", orange: "E8641E" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.title = (process.argv[4] === "appendix") ? "Appendix: every table and chart" : "Which City Drives RideShare Revenue, and Why?";
pres.author = "Connor Hairgrove";
pres.subject = "BUS 310 Final Project";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

const FOOT = "BUS 310 · RideShare city revenue · Connor Hairgrove";

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "Title Dark",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 2.0, fontSize: 44, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.25, w: 11.0, h: 1.4, fontSize: 18, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.7, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.95, fontSize: 28, bold: true, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.text1, transparency: 40, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: "5B6170", align: "right" },
});
pres.defineSlideMaster({
  title: "Appendix",
  background: { color: C.background2 },
  margin: [0.5, 0.6, 0.7, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.95, fontSize: 26, bold: true, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: FOOT + " · Appendix", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.text1, transparency: 40, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: "5B6170", align: "right" },
});
pres.defineSlideMaster({
  title: "Section Dark",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 11.0, h: 1.0, fontSize: 18, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});

// ---------- Helpers ----------
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  catAxisLabelColor: "5B6170", valAxisLabelColor: "5B6170", dataLabelColor: "1B1F2A", titleColor: "1B1F2A", legendColor: "1B1F2A",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontSize: 11, titleFontSize: 14, legendFontSize: 12 };
const grid = () => ({ color: "E3E6EC", size: 0.75 });

function note(slide, lines) { slide.addNotes(lines.join("\n")); }

function table(slide, header, rows, opts) {
  const o = Object.assign({ fontSize: 12, colW: null, align: null }, opts);
  const hdr = header.map((h, i) => ({ text: h, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: o.align ? o.align[i] : (i === 0 ? "left" : "right"), valign: "middle" } }));
  const body = rows.map((r, ri) => r.map((v, i) => {
    const cell = typeof v === "object" ? v : { text: String(v) };
    cell.options = Object.assign({ color: C.text1, fill: { color: ri % 2 ? C.background2 : C.background1 }, align: o.align ? o.align[i] : (i === 0 ? "left" : "right"), valign: "middle" }, cell.options || {});
    return cell;
  }));
  slide.addTable([hdr, ...body], { x: o.x, y: o.y, w: o.w, colW: o.colW || undefined, fontSize: o.fontSize, fontFace: "Calibri", border: { type: "solid", pt: 0.5, color: "D5D9E2" }, margin: 0.06, rowH: o.rowH || 0.32, objectName: o.name || "Table" });
}

function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.12, objectName: name });
}
function txt(slide, runs, o) {
  slide.addText(runs, Object.assign({ isTextBox: true, margin: 0, valign: "top", fontFace: undefined }, o));
}

const cs = csv("city_summary.csv");
const gapTop = csv("gap_decomposition_vs_top.csv");
const gapAvg = csv("gap_decomposition_vs_average.csv");
const drivers = csv("drivers_by_city.csv");
const fit = csv("regression_fit.csv");
const coefs = csv("regression_coefficients.csv");
const bands = csv("revenue_by_distance_band.csv");
const rates = csv("rates_by_city.csv");
const fareChk = csv("fare_formula_check.csv");
const rowFlow = csv("row_flow.csv");
const chiPay = csv("chi2_payment_table.csv");
const chiCan = csv("chi2_cancel_table.csv");

const byCity = Object.fromEntries(cs.map((r) => [r.city, r]));
const total = cs.reduce((s, r) => s + +r.total_collected_revenue, 0);
const gapSum = R.gap_totals_vs_top || {};
const gTot = gapTop.filter((r) => r.city !== "Houston");
const gapTotal = gTot.reduce((s, r) => s + +r.gap, 0);
const perTripTotal = gTot.reduce((s, r) => s + +r.per_trip_effect, 0);
const volTotal = gTot.reduce((s, r) => s + +r.volume_effect, 0);
const perTripShare = perTripTotal / gapTotal;
const shortShare = {};
for (const c of Object.keys(CITY)) {
  const rs = bands.filter((b) => b.city === c);
  const n = rs.reduce((s, b) => s + +b.completed_trips, 0);
  const short = rs.filter((b) => +b.band_start_km < 10).reduce((s, b) => s + +b.completed_trips, 0);
  shortShare[c] = short / n;
}
const revPerDriver = Object.fromEntries(drivers.map((d) => [d.city, +byCity[d.city].total_collected_revenue / +d.active_drivers]));
const fitBy = Object.fromEntries(fit.map((f) => [f.model, f]));
const fareMismatch = fareChk.reduce((s, r) => s + +r.total_fare_mismatches + +r.base_fare_mismatches, 0);
const fareTrips = fareChk.reduce((s, r) => s + +r.n_trips, 0);
const kmHL = (+byCity["Houston"].avg_distance_km + +byCity["Los Angeles"].avg_distance_km) / 2;
const kmNC = (+byCity["New York"].avg_distance_km + +byCity["Chicago"].avg_distance_km) / 2;

// ================= MAIN DECK =================
const MODE = process.argv[4] || "all"; // "main", "appendix" or "all"
const GREY = "B8BEC9", DGREY = "6B7383", ORANGE = "E8641E", NAVY = "14213D";
const pct0 = (x) => Math.round(100 * +x) + "%";
const big = { fontSize: 15, catAxisLabelFontSize: 16, valAxisLabelFontSize: 13, dataLabelFontSize: 16, titleFontSize: 16 };
if (MODE !== "appendix") {
pres.addSection({ title: "Presentation" });

// 1. Title
{
  const s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Presentation" });
  s.addText("Houston wins on longer trips, not higher prices", { placeholder: "title" });
  s.addText("Which city earns the most, and why?\nConnor Hairgrove · BUS 310 · December 2026", { placeholder: "body" });
  note(s, [
    "[0:00–0:15] OPEN",
    "Our question: which of four cities brings in the most collected revenue, and is the gap about trip volume or revenue per trip? Short answer: Houston, $183,343, 31% of the total, and it wins on longer trips, not higher prices.",
  ]);
}

// 2. The answer in three numbers
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("The answer in three numbers", { placeholder: "title" });
  const stats = [
    ["$183K", "Houston's revenue", "#1 of 4 cities"],
    [Math.round(perTripShare * 100) + "%", "of the gap is $ per trip", "not number of trips"],
    [kmHL.toFixed(0) + " vs " + kmNC.toFixed(0), "km per trip", "Houston & LA vs NY & Chicago"],
  ];
  stats.forEach((st, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 3.6, HEX.tint, "Stat card " + (i + 1));
    txt(s, st[0], { x: x + 0.2, y: 2.0, w: 3.45, h: 1.3, fontSize: 54, bold: true, color: C.accent1, fontFace: "Arial", align: "center", objectName: "Stat value " + (i + 1) });
    txt(s, st[1], { x: x + 0.2, y: 3.45, w: 3.45, h: 0.6, fontSize: 22, bold: true, color: C.text2, align: "center", objectName: "Stat label " + (i + 1) });
    txt(s, st[2], { x: x + 0.2, y: 4.1, w: 3.45, h: 0.6, fontSize: 16, color: C.text1, align: "center", objectName: "Stat detail " + (i + 1) });
  });
  card(s, 0.6, 5.55, 12.1, 1.1, HEX.navy, "Recommendation box");
  txt(s, "Recommendation: pilot first, don't roll out", { x: 0.9, y: 5.55, w: 11.5, h: 1.1, fontSize: 26, bold: true, color: C.background1, align: "center", valign: "middle", objectName: "Recommendation" });
  note(s, [
    "[0:15–0:50] THE ANSWER — EXECUTIVES",
    "Houston collected $183,343, number one of four.",
    "74% of the $146,636 gap between Houston and the other three cities is lower revenue per trip; only 26% is fewer trips.",
    "Why: Houston and LA trips average 22 km, New York and Chicago 14 — and every city charges the same.",
    "So we recommend tests, not a rollout: two 60-day pilots, which I'll show at the end.",
  ]);
}

// 3. One question, three branches
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Three questions we tested, one that mattered", { placeholder: "title" });
  const br = [
    ["Trip length & surge", "Linear regression (prediction)", "Explains 90%", "of revenue per trip", true],
    ["Payment failures", "Chi-square test", "No difference", "2.5–2.9% in every city", false],
    ["Cancellations", "Chi-square test", "No difference", "14–16% in every city", false],
  ];
  br.forEach((b, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 4.6, b[4] ? HEX.navy : HEX.tint, "Branch card " + (i + 1));
    const fg = b[4] ? C.background1 : C.text2;
    txt(s, "Branch " + (i + 1), { x: x + 0.3, y: 1.85, w: 3.25, h: 0.4, fontSize: 14, bold: true, color: b[4] ? "F59A62" : DGREY, objectName: "Branch label " + (i + 1) });
    txt(s, b[0], { x: x + 0.3, y: 2.3, w: 3.25, h: 0.6, fontSize: 24, bold: true, color: fg, objectName: "Branch name " + (i + 1) });
    txt(s, b[1], { x: x + 0.3, y: 2.95, w: 3.25, h: 0.45, fontSize: 14, color: b[4] ? "C9CEDA" : C.text1, objectName: "Branch method " + (i + 1) });
    txt(s, b[2], { x: x + 0.3, y: 3.9, w: 3.25, h: 0.8, fontSize: 32, bold: true, color: b[4] ? "F59A62" : DGREY, objectName: "Branch result " + (i + 1) });
    txt(s, b[3], { x: x + 0.3, y: 4.75, w: 3.25, h: 0.5, fontSize: 16, color: b[4] ? C.background1 : C.text1, objectName: "Branch detail " + (i + 1) });
  });
  txt(s, "Answer: the gap is trip length, not prices, payments or cancellations", { x: 0.6, y: 6.3, w: 12.1, h: 0.45, fontSize: 18, bold: true, color: C.text2, align: "center", objectName: "Branch takeaway" });
  note(s, [
    "[0:50–1:20] BRANCHES — DATA LEADER",
    "We tested three branches. Branch one is our prediction: a linear regression trained on 13,462 trips and tested on 3,365 it never saw. Trip length and surge explain 90% of revenue per trip.",
    "Branches two and three are chi-square tests: payment failures (p = " + num(R.chi2_payment.p, 2) + ") and cancellations (p = " + num(R.chi2_cancel.p, 2) + ") are the same in every city, so they don't explain the gap.",
    "Each branch moved the answer: one pointed to trip length, two ruled out other causes.",
  ]);
}

// 4. The gap is dollars per trip
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Each city's gap to Houston is mostly dollars per trip", { placeholder: "title" });
  const g = ["Los Angeles", "New York", "Chicago"].map((c) => gapTop.find((r) => r.city === c));
  s.addChart(pres.charts.BAR, [
    { name: "Number of trips", labels: g.map((r) => r.city), values: g.map((r) => Math.round(+r.volume_effect)) },
    { name: "Dollars per trip", labels: g.map((r) => r.city), values: g.map((r) => Math.round(+r.per_trip_effect)) },
  ], Object.assign({}, chartText, big, {
    x: 0.6, y: 1.5, w: 8.6, h: 5.2, barDir: "col", barGrouping: "stacked", chartColors: [GREY, ORANGE],
    showTitle: false, showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: "$#,##0",
    valAxisLabelFormatCode: "$#,##0", valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: gap decomposition",
  }));
  txt(s, [{ text: "Orange", options: { bold: true, color: C.accent1 } }, { text: " = fewer dollars per trip", options: { color: C.text1 } }], { x: 9.5, y: 2.0, w: 3.2, h: 0.5, fontSize: 20, objectName: "Key orange" });
  txt(s, [{ text: "Grey", options: { bold: true, color: DGREY } }, { text: " = fewer (or more) trips", options: { color: C.text1 } }], { x: 9.5, y: 2.6, w: 3.2, h: 0.5, fontSize: 20, objectName: "Key grey" });
  txt(s, [{ text: "New York runs more trips than Houston", options: { bold: true, breakLine: true } }, { text: "and still trails by $46K", options: {} }], { x: 9.5, y: 3.7, w: 3.2, h: 1.2, fontSize: 20, color: C.text2, objectName: "NY callout" });
  note(s, [
    "[1:20–1:48] WHERE THE GAP COMES FROM — EXECUTIVES",
    "Each bar is one city's gap to Houston, split in two. Orange is lower dollars per trip; grey is fewer trips.",
    "New York runs more trips than Houston, 4,836 to 4,432 — that's the grey bar above zero — yet trails by $46,344 because it collects $28.33 a trip against $41.37, a $60,422 per-trip gap.",
    "LA is the mirror image: the most per trip, the fewest trips. The two pieces add up to each city's gap exactly.",
  ]);
}

// 5. Why: longer trips, same prices
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Houston and LA trips are 60% longer, and every city charges the same", { placeholder: "title" });
  const order = ["Los Angeles", "Houston", "Chicago", "New York"];
  s.addChart(pres.charts.BAR, [{ name: "Average km per trip", labels: order, values: order.map((c) => +(+byCity[c].avg_distance_km).toFixed(0)) }], Object.assign({}, chartText, big, {
    x: 0.6, y: 1.5, w: 7.2, h: 5.2, barDir: "col", chartColors: order.map((c) => (c === "Houston" || c === "Los Angeles" ? ORANGE : GREY)),
    showTitle: true, title: "Average trip length (km)", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0 \"km\"",
    valAxisMinVal: 0, valAxisMaxVal: 25, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: average trip length",
  }));
  card(s, 8.2, 1.7, 4.5, 4.8, HEX.tint, "Same price card");
  txt(s, "0", { x: 8.4, y: 2.0, w: 4.1, h: 1.4, fontSize: 88, bold: true, color: C.accent1, fontFace: "Arial", align: "center", objectName: "Zero mismatches" });
  txt(s, "price differences in 20,000 trips", { x: 8.4, y: 3.45, w: 4.1, h: 0.9, fontSize: 22, bold: true, color: C.text2, align: "center", objectName: "Zero label" });
  txt(s, "One fare formula everywhere:\n$2.50 + $1.10/km + $0.20/min, × surge", { x: 8.4, y: 4.6, w: 4.1, h: 1.2, fontSize: 16, color: C.text1, align: "center", objectName: "Formula" });
  note(s, [
    "[1:48–2:21] WHY — PARTNERS",
    "The obvious guess is that some cities charge more. They don't. All 20,000 trips follow one formula: $2.50 plus $1.10 a kilometer plus 20 cents a minute, times surge. Zero mismatches.",
    "What differs is trip length: Houston and LA average 22 to 23 km, New York and Chicago 14.",
    "And the mix: 45% of Chicago trips and 41% of New York trips are under 10 km, against 25% in Houston and 11% in LA. (Appendix A13 shows a same-length trip earns the same in every city.)",
  ]);
}

// 6. The prediction
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Trip length and surge predict 90% of revenue per trip; the city adds almost nothing", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Share of revenue per trip explained (R²)", labels: ["City only", "+ trip length & surge", "+ length × surge (final)"], values: ["A", "B", "C"].map((m) => Math.round(100 * +fitBy[m].r2)) }], Object.assign({}, chartText, big, {
    x: 0.6, y: 1.6, w: 7.6, h: 5.1, barDir: "col", chartColors: [GREY, GREY, ORANGE],
    showTitle: true, title: "How much of revenue per trip each model explains (R², %)", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\"%\"",
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: model R2 ladder",
  }));
  card(s, 8.6, 1.7, 4.1, 2.3, HEX.tint, "Premium card");
  txt(s, [{ text: "City premium", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "$13–15 → under $1", options: { bold: true, fontSize: 30, color: C.accent1, breakLine: true } },
    { text: "per trip, once trip length is counted", options: { fontSize: 15, color: C.text1 } }], { x: 8.85, y: 1.9, w: 3.6, h: 2.0, objectName: "Premium text" });
  card(s, 8.6, 4.2, 4.1, 2.3, HEX.tint, "Test card");
  txt(s, [{ text: "Tested on new trips", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "≈ $8 typical miss", options: { bold: true, fontSize: 30, color: C.accent1, breakLine: true } },
    { text: "on 3,365 trips the model never saw", options: { fontSize: 15, color: C.text1 } }], { x: 8.85, y: 4.4, w: 3.6, h: 2.0, objectName: "Test text" });
  note(s, [
    "[2:21–3:03] THE PREDICTION — DATA LEADER",
    "Model A uses city alone: R² 0.07, and Houston and LA look $13 to $15 a trip richer than Chicago.",
    "Model B adds distance and surge: R² 0.81, and those premiums fall under a dollar.",
    "Model C adds distance times surge, because surge multiplies the whole fare: R² 0.90, and 0.91 on the held-out trips, with a typical error of about $8 (RMSE $8.33 in sample, $8.38 on test).",
    "Every predictor is known when a ride is requested; fare, duration and payment status were left out as leakage.",
    "Q&A backup: Model C leaves small LA (+$0.77) and NY (+$0.49) terms, most likely minutes per km. Full coefficients: appendix A7 and A14.",
  ]);
}

// 7. Ruled out + assumptions + checks
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Payment failures and cancellations are the same in every city", { placeholder: "title" });
  const cities = Object.keys(CITY);
  const rb = Object.fromEntries(rates.map((r) => [r.city, r]));
  const small = Object.assign({}, chartText, { catAxisLabelFontSize: 13, dataLabelFontSize: 14, titleFontSize: 15 });
  s.addChart(pres.charts.BAR, [{ name: "Payment failed or refunded", labels: cities, values: cities.map((c) => Math.round(100 * +rb[c].fail_rate)) }], Object.assign({}, small, {
    x: 0.6, y: 1.5, w: 5.9, h: 3.4, barDir: "col", chartColors: [GREY], showTitle: true, title: "Payments failed (%)",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\"%\"", valAxisMinVal: 0, valAxisMaxVal: 4, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: payment failure rate",
  }));
  s.addChart(pres.charts.BAR, [{ name: "Cancelled", labels: cities, values: cities.map((c) => Math.round(100 * +rb[c].cancel_rate)) }], Object.assign({}, small, {
    x: 6.8, y: 1.5, w: 5.9, h: 3.4, barDir: "col", chartColors: [GREY], showTitle: true, title: "Trips cancelled (%)",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\"%\"", valAxisMinVal: 0, valAxisMaxVal: 20, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: cancellation rate",
  }));
  card(s, 0.6, 5.15, 5.9, 1.55, HEX.tint, "Assumptions card");
  txt(s, [{ text: "Assumptions", options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } },
    { text: "Failed payments = $0 · trip belongs to pickup city · distance = route estimate · all trips 2022–24 · revenue, not profit", options: { fontSize: 14, color: C.text1 } }],
    { x: 0.85, y: 5.28, w: 5.4, h: 1.35, objectName: "Assumptions" });
  card(s, 6.8, 5.15, 5.9, 1.55, HEX.tint, "Checks card");
  txt(s, [{ text: "Checked", options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } },
    { text: "✓ Instructor baseline matched   ✓ 52 / 52 tests pass   ✓ Every number recomputed independently", options: { fontSize: 14, color: C.text1 } }],
    { x: 7.05, y: 5.28, w: 5.4, h: 1.35, objectName: "Checks" });
  note(s, [
    "[3:03–3:43] RIGOR AND ASSUMPTIONS — DATA LEADER",
    "Payment failures, 2.5 to 2.9%, and cancellations, 14 to 16%, are the same in every city: Cramér's V under 0.02 (p = " + num(R.chi2_payment.p, 2) + " and " + num(R.chi2_cancel.p, 2) + ").",
    "Our assumptions: failed or refunded payments count as zero, a trip belongs to its pickup city, distance stands for the upfront route estimate, and this is every trip from January 2022 to June 2024, not a sample. It's revenue, not profit.",
    "We reproduced the instructor's baseline (16,827 trips, $35.93 mean fare, $26.44 SD), passed 52 of 52 checks, and a separate AI agent recomputed every number blind.",
    "Row flow (appendix A1): 20,000 trips → 16,827 completed (3,173 dropped: 2,966 cancelled, 207 in progress); every join drops 0 rows.",
  ]);
}

// 8. Next steps: two pilots
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Next: two 60-day pilots, scaled only if they beat a control group", { placeholder: "title" });
  const pilots = [
    ["Pilot 1", "Win longer trips", "New York & Chicago", "Airport and cross-town promotions", "$ per trip vs. control zones"],
    ["Pilot 2", "Keep drivers", "Houston & LA", "Driver-retention offer", "Active drivers vs. prior months"],
  ];
  pilots.forEach((p, i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.6, 5.95, 4.0, i === 0 ? HEX.navy : HEX.tint, "Pilot card " + (i + 1));
    const dark = i === 0;
    txt(s, p[0], { x: x + 0.35, y: 1.85, w: 5.2, h: 0.4, fontSize: 15, bold: true, color: dark ? "F59A62" : C.accent1, objectName: "Pilot label " + (i + 1) });
    txt(s, p[1], { x: x + 0.35, y: 2.3, w: 5.2, h: 0.8, fontSize: 34, bold: true, color: dark ? C.background1 : C.text2, objectName: "Pilot name " + (i + 1) });
    txt(s, [{ text: "Where  ", options: { bold: true } }, { text: p[2], options: { breakLine: true } },
      { text: "What  ", options: { bold: true } }, { text: p[3], options: { breakLine: true } },
      { text: "Measure  ", options: { bold: true } }, { text: p[4] }],
      { x: x + 0.35, y: 3.3, w: 5.2, h: 2.1, fontSize: 18, color: dark ? C.background1 : C.text1, paraSpaceAfter: 8, objectName: "Pilot details " + (i + 1) });
  });
  txt(s, "Then: scale what wins · add cost data to measure profit", { x: 0.6, y: 5.9, w: 12.1, h: 0.6, fontSize: 20, bold: true, color: C.text2, align: "center", objectName: "Then line" });
  note(s, [
    "[3:43–4:18] NEXT STEPS — PARTNERS",
    "Because we found relationships, not proof of cause, we recommend pilots, not a rollout.",
    "Pilot 1, New York and Chicago: airport and cross-town promotions in selected zones for 60 days, measuring average km and $ per trip against matched control zones.",
    "Pilot 2, Houston and LA: a driver-retention offer, measuring active drivers and trips per driver. Each active driver brought in about $1,950 there over 30 months.",
    "Days 31–60: scale only what beats control. By day 90: add driver-pay and cost data so we can talk about profit. Owners are suggested in appendix A15, to be confirmed with the partner team.",
  ]);
}

// 9. Stewardship
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Stewardship guided the recommendation", { placeholder: "title" });
  const cols = [
    ["Invest where it bears fruit", "Matthew 25:14–30"],
    ["One honest price for everyone", "Proverbs 11:1"],
    ["More good trips for drivers", "Caring for their livelihoods"],
  ];
  cols.forEach((c, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.8, 3.85, 3.8, HEX.tint, "Stewardship card " + (i + 1));
    s.addShape(pres.shapes.OVAL, { x: x + 1.5, y: 2.2, w: 0.85, h: 0.85, fill: { color: C.text2 }, line: { type: "none" }, objectName: "Stewardship badge " + (i + 1) });
    txt(s, String(i + 1), { x: x + 1.5, y: 2.2, w: 0.85, h: 0.85, fontSize: 26, bold: true, color: C.background1, align: "center", valign: "middle", objectName: "Stewardship number " + (i + 1) });
    txt(s, c[0], { x: x + 0.3, y: 3.35, w: 3.25, h: 1.2, fontSize: 24, bold: true, color: C.text2, align: "center", objectName: "Stewardship heading " + (i + 1) });
    txt(s, c[1], { x: x + 0.3, y: 4.6, w: 3.25, h: 0.5, fontSize: 16, italic: true, color: C.text1, align: "center", objectName: "Stewardship ref " + (i + 1) });
  });
  note(s, [
    "[4:18–4:38] STEWARDSHIP",
    "Two principles guided this. The Parable of the Talents: put resources where they bear fruit. And Proverbs 11:1, an honest balance: every rider in every city pays by the same rule.",
    "Growth should come from more good trips for drivers, not from squeezing them.",
  ]);
}

// 10. Close
{
  const s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Presentation" });
  s.addText("Houston wins on longer trips, not higher prices", { placeholder: "title" });
  s.addText("Pilot longer trips in New York & Chicago · pilot driver retention in Houston & LA · keep one price\nQuestions?", { placeholder: "body" });
  note(s, [
    "[4:38–4:55] CLOSE (5 seconds of buffer to 5:00)",
    "So: Houston wins on longer trips, not higher prices. Pilot longer trips in New York and Chicago, pilot driver retention in Houston and LA, and keep one price list. Thank you. Every table is in our appendix.",
  ]);
}
}

if (MODE !== "main") {
// ================= APPENDIX =================
pres.addSection({ title: "Appendix" });
{
  const s = pres.addSlide({ masterName: "Section Dark", sectionTitle: "Appendix" });
  s.addText("Appendix: every table and chart", { placeholder: "title" });
  s.addText("A1 data pipeline · A2 revenue and drivers · A3 gap decomposition · A4 distance bands · A5 fare formula · A6–A8 regression · A9–A11 chi-square and rates · A12–A14 charts from the earlier deck · A15 90-day plan", { placeholder: "body" });
  note(s, ["Backup for Q&A. Not presented live."]);
}

// A1 pipeline + baseline
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A1 · Baseline reproduced and row flow: no row lost to a join", { placeholder: "title" });
  const b = R.instructor_baseline;
  table(s, ["Instructor baseline", "Target", "Reproduced", "Result"], b.checks.map((c) => [c.check, c.check.startsWith("Completed") ? int(c.target) : money2(c.target), c.check.startsWith("Completed") ? int(c.reproduced) : money2(c.reproduced), c.result]),
    { x: 0.6, y: 1.5, w: 7.0, colW: [3.0, 1.2, 1.6, 1.2], fontSize: 13, name: "Table: baseline" });
  const bc = b.billed_to_collected;
  table(s, ["Billed → collected bridge", "Amount"], [
    ["Billed fares, completed trips", money2(bc.billed)], ["− Failed payments", "−" + money2(bc.failed)], ["− Refunded payments", "−" + money2(bc.refunded)],
    [{ text: "= Collected revenue", options: { bold: true } }, { text: money2(bc.collected), options: { bold: true } }], ["Per trip: billed vs collected", money2(bc.billed_per_trip) + " vs " + money2(bc.collected_per_trip)],
  ], { x: 7.9, y: 1.5, w: 4.8, colW: [3.0, 1.8], fontSize: 13, name: "Table: billed to collected" });
  table(s, ["Dataset", "Step", "Before", "After", "Dropped", "Note"], rowFlow.map((r) => [r.dataset, r.step, int(r.n_before), int(r.n_after), int(r.dropped), r.note]),
    { x: 0.6, y: 3.65, w: 12.1, colW: [1.9, 4.3, 1.0, 1.0, 0.9, 3.0], fontSize: 11, rowH: 0.36, align: ["left", "left", "right", "right", "right", "left"], name: "Table: row flow" });
  note(s, ["Instructor's AGENTS.md requires the baseline before new work and n / rows dropped after every filter or join. Source: data/results.json, data/row_flow.csv."]);
}

// A2 city summary + drivers
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A2 · Revenue by city and driver supply", { placeholder: "title" });
  table(s, ["City", "Completed trips", "Collected", "$ / trip", "Billed", "Failed / refunded", "Avg km", "Avg surge", "Share"],
    cs.map((r) => [r.city, int(r.completed_trips), money0(r.total_collected_revenue), money2(r.avg_collected_per_trip), money0(r.total_billed), int(r.n_failed_or_refunded), num(r.avg_distance_km, 2), num(r.avg_surge, 3) + "×", pct1(r.revenue_share)]),
    { x: 0.6, y: 1.5, w: 12.1, fontSize: 13, name: "Table: city summary" });
  table(s, ["City", "Registered drivers", "Active drivers", "Completed trips", "Trips / active driver", "Trips / registered driver", "Collected / active driver"],
    drivers.map((d) => [d.city, int(d.registered_drivers), int(d.active_drivers), int(d.completed_trips), num(d.trips_per_active_driver, 1), num(d.trips_per_registered_driver, 1), money0(revPerDriver[d.city])]),
    { x: 0.6, y: 4.0, w: 12.1, fontSize: 13, name: "Table: drivers by city" });
  txt(s, "Active drivers vs completed trips across the four cities: r = " + num(R.r_drivers_trips, 3) + ". Each driver works in one city only. Source: data/city_summary.csv, data/drivers_by_city.csv.", { x: 0.6, y: 6.2, w: 12.1, h: 0.5, fontSize: 12, color: C.text1, objectName: "A2 note" });
  note(s, ["Collected / active driver is computed for this deck: collected revenue ÷ active drivers, over Jan 2022–Jun 2024."]);
}

// A3 gap decomposition tables
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A3 · Gap decomposition: volume effect + per-trip effect = gap, exactly", { placeholder: "title" });
  table(s, ["City vs Houston", "Trips", "$ / trip", "Gap", "Volume effect", "Per-trip effect"],
    gapTop.map((r) => r.city === "Houston" ? [r.city + " (reference)", int(r.completed_trips), money2(r.avg_collected_per_trip), "—", "—", "—"] : [r.city, int(r.completed_trips), money2(r.avg_collected_per_trip), signed0(r.gap), signed0(r.volume_effect), signed0(r.per_trip_effect)]).concat([[{ text: "Total, 3 trailing cities", options: { bold: true } }, "", "", { text: signed0(gapTotal), options: { bold: true } }, { text: signed0(volTotal) + " (" + Math.round(100 * volTotal / gapTotal) + "%)", options: { bold: true } }, { text: signed0(perTripTotal) + " (" + Math.round(100 * perTripShare) + "%)", options: { bold: true } }]]),
    { x: 0.6, y: 1.5, w: 12.1, fontSize: 13, name: "Table: gap vs Houston" });
  table(s, ["City vs 4-city average", "Gap", "Volume effect", "Per-trip effect"],
    gapAvg.map((r) => [r.city, signed0(r.gap), signed0(r.volume_effect), signed0(r.per_trip_effect)]),
    { x: 0.6, y: 4.0, w: 8.0, fontSize: 13, name: "Table: gap vs average" });
  txt(s, "Midpoint method: volume effect = Δtrips × average of the two $/trip values; per-trip effect = Δ$/trip × average of the two trip counts. Source: data/gap_decomposition_vs_top.csv, data/gap_decomposition_vs_average.csv.",
    { x: 8.9, y: 4.0, w: 3.8, h: 2.0, fontSize: 12, color: C.text1, objectName: "A3 note" });
  note(s, ["The two parts sum to the gap to within floating-point rounding (residual < $0.0001)."]);
}

// A4 distance bands pivot
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A4 · Collected revenue per trip by distance band (trips in brackets)", { placeholder: "title" });
  const order = ["0-5", "5-10", "10-15", "15-20", "20-25", "25-30", "30-35", "35-40", "40+"];
  const cities = Object.keys(CITY);
  table(s, ["Distance band", ...cities], order.map((b) => [b + " km", ...cities.map((c) => { const r = bands.find((x) => x.city === c && x.distance_band_km === b); return r ? money2(r.avg_collected_per_trip) + "  (" + int(r.completed_trips) + ")" : "—"; })]),
    { x: 0.6, y: 1.5, w: 12.1, fontSize: 13, rowH: 0.42, name: "Table: distance bands" });
  txt(s, "New York has no trips over 35 km; Chicago has only 19 over 40 km. Source: data/revenue_by_distance_band.csv.", { x: 0.6, y: 6.0, w: 12.1, h: 0.5, fontSize: 12, color: C.text1, objectName: "A4 note" });
  note(s, ["Same-length trips earn nearly the same in every city; the main-deck chart shows bands 0–35 km where every city has trips."]);
}

// A5 fare formula + distance vs revenue scatter
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A5 · One fare formula, and longer average trips earn more per trip", { placeholder: "title" });
  table(s, ["City", "Trips checked", "Base-fare mismatches", "Total-fare mismatches", "Max error"],
    fareChk.map((r) => [r.city, int(r.n_trips), int(r.base_fare_mismatches), int(r.total_fare_mismatches), "$" + num(r.max_total_fare_error, 3)]),
    { x: 0.6, y: 1.5, w: 6.3, colW: [1.4, 1.2, 1.3, 1.3, 1.1], fontSize: 12, name: "Table: fare formula check" });
  txt(s, "base fare = $2.50 + $1.10 × km + $0.20 × minutes;  total fare = base × surge. Checked on all 20,000 trips, every status. Source: data/fare_formula_check.csv.", { x: 0.6, y: 3.6, w: 6.3, h: 0.9, fontSize: 12, color: C.text1, objectName: "A5 note" });
  const cities = Object.keys(CITY);
  s.addChart(pres.charts.SCATTER, [
    { name: "Avg km per trip", values: cities.map((c) => +(+byCity[c].avg_distance_km).toFixed(2)) },
    ...cities.map((c) => ({ name: c, values: cities.map((k) => (k === c ? +(+byCity[c].avg_collected_per_trip).toFixed(2) : null)) })),
  ], Object.assign({
    x: 7.2, y: 1.5, w: 5.5, h: 5.2, chartColors: cities.map((c) => CITY[c]), lineSize: 0, lineDataSymbolSize: 14,
    showTitle: true, title: "Average trip length vs collected $ per trip", valAxisLabelFormatCode: "0", valGridLine: grid(), catGridLine: { style: "none" },
    catAxisLabelFormatCode: "0", showLegend: true, legendPos: "b", valAxisMinVal: 20, valAxisMaxVal: 50, catAxisMinVal: 10, catAxisMaxVal: 25,
    showValAxisTitle: true, valAxisTitle: "$ per trip", showCatAxisTitle: true, catAxisTitle: "Average km per trip",
    valAxisTitleFontFace: "+mn-lt", catAxisTitleFontFace: "+mn-lt", valAxisTitleColor: "5B6170", catAxisTitleColor: "5B6170", valAxisTitleFontSize: 11, catAxisTitleFontSize: 11,
    objectName: "Chart: distance vs revenue per trip",
  }, chartText));
  note(s, ["Distance_km correlates r = " + num(R.route_distance_r, 3) + " with straight-line pickup-to-dropoff distance from the locations table, which supports treating it as the upfront route estimate."]);
}

// A6 model fit + predicted vs actual
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A6 · Model fit on training data and on 3,365 held-out trips", { placeholder: "title" });
  table(s, ["Model", "n", "R²", "Adj. R²", "RMSE", "Test R²", "Test RMSE"],
    fit.map((f) => [f.model, int(f.n), num(f.r2, 3), num(f.adj_r2, 3), money2(f.rmse), num(f.test_r2, 3), money2(f.test_rmse)]),
    { x: 0.6, y: 1.5, w: 6.3, colW: [0.8, 0.9, 0.8, 0.9, 0.9, 0.9, 1.1], fontSize: 12, name: "Table: regression fit" });
  table(s, ["Nested F-test", "F", "df", "p"], [
    ["A → B (add distance, surge)", int(R.f_test_a_b.f_stat), R.f_test_a_b.df1 + ", " + int(R.f_test_a_b.df2), pfmt(R.f_test_a_b.p)],
    ["B → C (add distance × surge)", int(R.f_test_b_c.f_stat), R.f_test_b_c.df1 + ", " + int(R.f_test_b_c.df2), pfmt(R.f_test_b_c.p)],
  ], { x: 0.6, y: 3.1, w: 6.3, colW: [3.0, 1.1, 1.1, 1.1], fontSize: 12, name: "Table: F-tests" });
  txt(s, "Split: 80/20, seed 42 (train " + int(R.split.train_n) + ", test " + int(R.split.test_n) + "). Predicting the training mean gives test RMSE " + money2(R.naive_test_rmse) + "; Model C cuts it to " + money2(fitBy.C.test_rmse) + ". Source: data/regression_fit.csv.",
    { x: 0.6, y: 4.3, w: 6.3, h: 1.2, fontSize: 12, color: C.text1, objectName: "A6 note" });
  s.addImage({ path: path.join(DATA, "charts", "05_predicted_vs_actual_test.png"), x: 7.2, y: 1.5, w: 5.5, h: 5.2, sizing: { type: "contain", w: 5.5, h: 5.2 }, altText: "Predicted vs actual collected revenue on the test set, Model C", objectName: "Image: predicted vs actual" });
  note(s, ["The predicted-vs-actual chart is the analysis's own picture (3,365 points). The diagonal streak at $0 is the 2.8% of trips with failed or refunded payments."]);
}

// A7 coefficients
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A7 · Regression coefficients, all three models (Chicago is the baseline)", { placeholder: "title" });
  table(s, ["Model", "Term", "Coefficient", "SE", "t", "p", "95% CI", "HC3 SE", "HC3 p"],
    coefs.map((r) => [r.model, r.term.replace("city_", "City: ").replace("_x_", " × "), num(r.coef, 3), num(r.se, 3), num(r.t, 2), pfmt(r.p), "[" + num(r.ci_low, 2) + ", " + num(r.ci_high, 2) + "]", num(r.se_hc3, 3), pfmt(r.p_hc3)]),
    { x: 0.6, y: 1.4, w: 12.1, colW: [0.7, 2.6, 1.2, 1.0, 1.0, 1.1, 2.1, 1.1, 1.3], fontSize: 10.5, align: ["left", "left", "right", "right", "right", "right", "right", "right", "right"], rowH: 0.29, name: "Table: coefficients" });
  note(s, ["Target: collected revenue per completed trip ($). OLS from the normal equations, written by hand; HC3 robust SEs computed by hand. Source: data/regression_coefficients.csv."]);
}

// A8 residuals
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A8 · Why Model C: the straight-line model curves, the interaction fixes it", { placeholder: "title" });
  s.addImage({ path: path.join(DATA, "charts", "07_residuals_model_b_vs_c.png"), x: 0.6, y: 1.45, w: 12.1, h: 5.3, sizing: { type: "contain", w: 12.1, h: 5.3 }, altText: "Residuals vs fitted values for Model B and Model C", objectName: "Image: residuals B vs C" });
  note(s, ["Surge multiplies the whole fare, so revenue is not a straight line in distance. Model B's residuals curve; adding distance × surge (Model C) flattens them. The $0 diagonal is failed/refunded payments."]);
}

// A9 chi-square payment
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A9 · Chi-square: payment failure × city (completed trips)", { placeholder: "title" });
  table(s, ["City", "Outcome", "Observed", "Expected", "(O − E)² / E"], chiPay.map((r) => [r.city, r.outcome, int(r.observed), num2c(r.expected), num(r.contribution, 2)]),
    { x: 0.6, y: 1.5, w: 7.6, colW: [1.7, 1.9, 1.3, 1.3, 1.4], fontSize: 13, align: ["left", "left", "right", "right", "right"], name: "Table: chi-square payment" });
  const P = R.chi2_payment;
  card(s, 8.6, 1.5, 4.1, 3.0, HEX.tint, "Chi-square payment summary card");
  txt(s, [{ text: "Not significant", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "χ² = " + num(P.chi2, 3) + ", df = " + P.df + ", p = " + num(P.p, 3), options: { fontSize: 15, breakLine: true } },
    { text: "Cramér's V = " + num(P.cramers_v, 3), options: { fontSize: 15, breakLine: true } },
    { text: "Smallest expected count " + num(P.min_expected, 1) + " (all > 5)", options: { fontSize: 15 } }], { x: 8.85, y: 1.7, w: 3.6, h: 2.6, color: C.text1, objectName: "Chi-square payment summary" });
  note(s, ["Expected = row total × column total ÷ n, computed by hand. Source: data/chi2_payment_table.csv."]);
}

// A10 chi-square cancel + by party
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A10 · Chi-square: cancellation × city (completed + cancelled requests)", { placeholder: "title" });
  table(s, ["City", "Outcome", "Observed", "Expected", "(O − E)² / E"], chiCan.map((r) => [r.city, r.outcome, int(r.observed), num2c(r.expected), num(r.contribution, 2)]),
    { x: 0.6, y: 1.5, w: 7.6, colW: [1.7, 1.9, 1.3, 1.3, 1.4], fontSize: 13, align: ["left", "left", "right", "right", "right"], name: "Table: chi-square cancellation" });
  const K = R.chi2_cancel;
  card(s, 8.6, 1.5, 4.1, 2.4, HEX.tint, "Chi-square cancellation summary card");
  txt(s, [{ text: "Not significant at α = 0.05", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "χ² = " + num(K.chi2, 3) + ", df = " + K.df + ", p = " + num(K.p, 3), options: { fontSize: 15, breakLine: true } },
    { text: "Cramér's V = " + num(K.cramers_v, 3), options: { fontSize: 15 } }], { x: 8.85, y: 1.7, w: 3.6, h: 2.0, color: C.text1, objectName: "Chi-square cancellation summary" });
  const party = Object.keys(CITY).map((c) => { const g = (who) => +(R.cancellations_by_party.find((x) => x.city === c && x.cancelled_by === who) || { n_cancelled: 0 }).n_cancelled; return [c, int(g("rider")), int(g("driver"))]; });
  table(s, ["Cancelled by", "Rider", "Driver"], party, { x: 8.6, y: 4.15, w: 4.1, colW: [1.7, 1.2, 1.2], fontSize: 13, name: "Table: cancellations by party" });
  note(s, ["Population: 19,793 requests (20,000 minus 207 in progress). Source: data/chi2_cancel_table.csv, results.json cancellations_by_party."]);
}

// A11 rates with CIs
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A11 · Payment failure and cancellation rates with 95% confidence intervals", { placeholder: "title" });
  table(s, ["City", "Payment failed / refunded", "95% CI", "Cancelled", "95% CI"],
    rates.map((r) => [r.city, pct1(r.fail_rate), pct1(r.fail_ci_low) + " – " + pct1(r.fail_ci_high), pct1(r.cancel_rate), pct1(r.cancel_ci_low) + " – " + pct1(r.cancel_ci_high)]),
    { x: 0.6, y: 1.5, w: 12.1, fontSize: 14, rowH: 0.45, name: "Table: rates with CIs" });
  txt(s, "Wilson score intervals, computed by hand. Every city's interval overlaps the others. Source: data/rates_by_city.csv.", { x: 0.6, y: 4.2, w: 12.1, h: 0.5, fontSize: 12, color: C.text1, objectName: "A11 note" });
  note(s, ["Rates and intervals back the 'what we ruled out' slide."]);
}


// A12 revenue by city chart
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A12 · Collected revenue by city: Houston #1, New York third despite the most trips", { placeholder: "title" });
  const order = ["Houston", "Los Angeles", "New York", "Chicago"];
  s.addChart(pres.charts.BAR, [{ name: "Collected revenue ($)", labels: order, values: order.map((c) => Math.round(+byCity[c].total_collected_revenue)) }], Object.assign({}, chartText, {
    x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "bar", chartColors: order.map((c) => (c === "Houston" ? ORANGE : GREY)),
    showTitle: false, showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$#,##0",
    valAxisLabelFormatCode: "$#,##0", valAxisMinVal: 0, valAxisMaxVal: 220000, valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false, catAxisOrientation: "maxMin",
    objectName: "Chart: revenue by city",
  }));
  table(s, ["City", "Trips", "$ / trip"], order.map((c) => [c, int(byCity[c].completed_trips), money2(byCity[c].avg_collected_per_trip)]), { x: 8.6, y: 1.8, w: 4.1, colW: [1.7, 1.1, 1.3], fontSize: 14, name: "Table: trips and $ per trip" });
  note(s, ["Source: data/city_summary.csv."]);
}

// A13 distance band line chart
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A13 · A trip of the same length earns the same in every city", { placeholder: "title" });
  const bandLabels = ["0-5", "5-10", "10-15", "15-20", "20-25", "25-30", "30-35"];
  const series = Object.keys(CITY).map((c) => ({ name: c, labels: bandLabels.map((b) => b + " km"),
    values: bandLabels.map((b) => +(+bands.find((r) => r.city === c && r.distance_band_km === b).avg_collected_per_trip).toFixed(2)) }));
  s.addChart(pres.charts.LINE, series, Object.assign({}, chartText, {
    x: 0.6, y: 1.5, w: 8.4, h: 5.2, chartColors: [NAVY, NAVY, NAVY, NAVY], lineSize: 2, lineDataSymbol: "circle", lineDataSymbolSize: 6,
    showTitle: true, title: "Collected $ per trip by trip length, one line per city",
    valAxisLabelFormatCode: "$#,##0", valAxisMinVal: 0, valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: revenue per trip by distance band",
  }));
  txt(s, "Chicago, Houston, Los Angeles and New York: the four lines overlap", { x: 1.5, y: 2.35, w: 3.8, h: 0.6, fontSize: 13, bold: true, color: C.text2, objectName: "Line label" });
  table(s, ["City", "Trips < 10 km"], ["Chicago", "New York", "Houston", "Los Angeles"].map((c) => [c, pct0(shortShare[c])]), { x: 9.3, y: 1.8, w: 3.4, colW: [1.9, 1.5], fontSize: 14, name: "Table: trip mix" });
  note(s, ["Bands over 35 km are left off the chart because New York has no trips there; see A4. Source: data/revenue_by_distance_band.csv."]);
}

// A14 coefficients by model chart
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A14 · Extra $ per trip vs Chicago shrinks to under $1 once trip length is in the model", { placeholder: "title" });
  const cities = ["Houston", "Los Angeles", "New York"];
  const get = (m, c) => +(+coefs.find((r) => r.model === m && r.term === "city_" + c).coef).toFixed(2);
  s.addChart(pres.charts.BAR, ["A", "B", "C"].map((m, i) => ({ name: ["Model A: city only", "Model B: + distance + surge", "Model C (final): + distance × surge"][i], labels: cities, values: cities.map((c) => get(m, c)) })), Object.assign({}, chartText, {
    x: 0.6, y: 1.5, w: 12.1, h: 5.2, barDir: "col", barGrouping: "clustered", chartColors: [GREY, DGREY, ORANGE],
    showTitle: true, title: "Light grey: city only · dark grey: + distance & surge · orange: final model", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$0.00",
    valAxisLabelFormatCode: "$0", valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: city coefficients by model",
  }));
  note(s, ["Source: data/regression_coefficients.csv."]);
}

// A15 90-day plan
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A15 · 90-day pilot plan with suggested owners and measures", { placeholder: "title" });
  const rows = [
    ["Days 1–30", "Launch an airport and cross-town promotion pilot in selected New York and Chicago zones", "Marketing + partner ops", "Avg km and $ per trip vs control zones"],
    ["Days 1–30", "Launch a driver-retention pilot in Houston and LA", "Driver operations", "Active drivers; trips per driver vs prior months"],
    ["Days 31–60", "Read both pilots; scale only what beats control", "BI + partner leads", "$ per trip; active drivers"],
    ["Days 31–60", "Keep one price list; A/B test any price change", "Pricing", "$ per trip; cancellation rate"],
    ["Days 61–90", "Add driver-pay and cost data to move from revenue to profit", "Data / BI", "Margin per trip by city"],
  ];
  table(s, ["When", "Action", "Owner (suggested)", "Measure"], rows, { x: 0.6, y: 1.5, w: 12.1, colW: [1.4, 5.6, 2.4, 2.7], fontSize: 14, rowH: 0.55, align: ["left", "left", "left", "left"], name: "Table: 90-day plan" });
  table(s, ["City", "Collected revenue per active driver (Jan 2022–Jun 2024)", "Trips per active driver"], ["Los Angeles", "Houston", "New York", "Chicago"].map((c) => [c, money0(revPerDriver[c]), num(drivers.find((d) => d.city === c).trips_per_active_driver, 0)]),
    { x: 0.6, y: 5.0, w: 12.1, colW: [2.4, 6.2, 3.5], fontSize: 13, rowH: 0.3, name: "Table: driver value" });
  note(s, ["Owners are suggested roles, to be confirmed with the partner team."]);
}

}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
