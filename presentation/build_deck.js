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
const signed0 = (x) => (+x < 0 ? "−$" : "+$") + Math.abs(Math.round(+x)).toLocaleString("en-US");
const int = (x) => Math.round(+x).toLocaleString("en-US");
const pct1 = (x) => (100 * +x).toFixed(1) + "%";
const num = (x, d) => (+x).toFixed(d);
const pfmt = (p) => (+p < 0.0001 ? "< 0.0001" : (+p).toFixed(4));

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

const MODE = process.argv[4] || "all"; // "main", "appendix" or "all"
if (MODE !== "appendix") {
// ================= MAIN DECK =================
pres.addSection({ title: "Presentation" });

// 1. Title
{
  const s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Presentation" });
  s.addText("Houston wins on longer trips, not higher prices", { placeholder: "title" });
  s.addText("Which city drives RideShare's collected revenue, and what should we do about it?\nBUS 310 Final Project · Connor Hairgrove · December 2026", { placeholder: "body" });
  note(s, [
    "[0:00–0:20] OPEN",
    "Four cities, one price list. Houston brought in $183,343, 31% of everything we collected. The reason is not price. It is trip length.",
    "Who this is for: executives get the decision on the next slide, our data leader gets the method on slides 5–6, and partners get a 90-day plan on slide 7.",
  ]);
}

// 2. The answer
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("The answer: grow trip length where it is short, protect drivers where it is long", { placeholder: "title" });
  const stats = [
    [money0(byCity["Houston"].total_collected_revenue), "Houston collected revenue, #1 of 4", pct1(byCity["Houston"].revenue_share) + " of " + money0(total) + " collected", "accent1"],
    [Math.round(perTripShare * 100) + "%", "of the " + money0(Math.abs(gapTotal)) + " gap to Houston", "is lower revenue per trip, not fewer trips", "accent2"],
    [kmHL.toFixed(0) + " vs " + kmNC.toFixed(0), "km per trip: Houston & LA vs NY & Chicago", fareMismatch + " fare mismatches in " + int(fareTrips) + " trips: one price list", "accent3"],
  ];
  stats.forEach((st, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 2.55, HEX.tint, "Stat card " + (i + 1));
    txt(s, st[0], { x: x + 0.3, y: 1.85, w: 3.3, h: 0.95, fontSize: 48, bold: true, color: C["accent" + (i + 1)], fontFace: "Arial", objectName: "Stat value " + (i + 1) });
    txt(s, st[1], { x: x + 0.3, y: 2.85, w: 3.3, h: 0.6, fontSize: 16, bold: true, color: C.text1, objectName: "Stat label " + (i + 1) });
    txt(s, st[2], { x: x + 0.3, y: 3.45, w: 3.3, h: 0.6, fontSize: 14, color: C.text1, objectName: "Stat detail " + (i + 1) });
  });
  card(s, 0.6, 4.45, 12.1, 2.2, HEX.navy, "Decision box");
  txt(s, [
    { text: "Decisions", options: { bold: true, fontSize: 18, color: C.background1, breakLine: true } },
    { text: "New York & Chicago: grow revenue per trip by winning longer trips (airport and cross-town), not by raising prices.", options: { bullet: true, fontSize: 16, color: C.background1, breakLine: true } },
    { text: "Houston & LA: protect volume by keeping drivers. Trips track active drivers almost one for one (r = " + num(R.r_drivers_trips, 2) + ").", options: { bullet: true, fontSize: 16, color: C.background1, breakLine: true } },
    { text: "Don't fund city-specific payment or cancellation fixes: the rates are the same in every city.", options: { bullet: true, fontSize: 16, color: C.background1 } },
  ], { x: 0.95, y: 4.65, w: 11.4, h: 1.9, paraSpaceAfter: 6, objectName: "Decisions" });
  note(s, [
    "[0:20–0:57] THE ANSWER — EXECUTIVES",
    "Bottom line: Houston leads at $183,343, 31% of $586,738 collected.",
    "74% of the combined $146,636 gap between Houston and the other three cities is lower revenue per trip; only 26% is fewer trips.",
    "Why: Houston and LA trips average about 22 km, New York and Chicago about 14 km — and every city uses the same fare formula (zero mismatches in 20,000 trips).",
    "Three decisions: (1) NY & Chicago — win longer trips, don't raise prices. (2) Houston & LA — protect driver supply. (3) Don't spend on city-specific payment or cancellation fixes.",
    "PARTNER hook: slide 7 turns these into a 90-day plan with owners and KPIs.",
  ]);
}

// 3. Where the gap comes from
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("New York runs the most trips but ranks third: the gap is dollars per trip", { placeholder: "title" });
  const order = ["Houston", "Los Angeles", "New York", "Chicago"];
  s.addChart(pres.charts.BAR, [{ name: "Collected revenue ($)", labels: order, values: order.map((c) => Math.round(+byCity[c].total_collected_revenue)) }], Object.assign({
    x: 0.6, y: 1.5, w: 5.9, h: 5.2, barDir: "bar", chartColors: order.map((c) => CITY[c]),
    showTitle: true, title: "Collected revenue by city (completed trips)", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$#,##0",
    valAxisLabelFormatCode: "$#,##0", valAxisMinVal: 0, valAxisMaxVal: 220000, valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false, catAxisOrientation: "maxMin",
    objectName: "Chart: revenue by city",
  }, chartText));
  const g = ["Los Angeles", "New York", "Chicago"].map((c) => gapTop.find((r) => r.city === c));
  s.addChart(pres.charts.BAR, [
    { name: "Fewer / more trips (volume)", labels: g.map((r) => r.city), values: g.map((r) => Math.round(+r.volume_effect)) },
    { name: "Lower / higher $ per trip", labels: g.map((r) => r.city), values: g.map((r) => Math.round(+r.per_trip_effect)) },
  ], Object.assign({
    x: 6.8, y: 1.5, w: 5.9, h: 5.2, barDir: "col", barGrouping: "stacked", chartColors: ["6A4CE2", "E8641E"],
    showTitle: true, title: "Each city's revenue gap to Houston, split in two", showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: "$#,##0", dataLabelColor: "FFFFFF",
    valAxisLabelFormatCode: "$#,##0", valGridLine: grid(), catGridLine: { style: "none" }, showLegend: true, legendPos: "b",
    objectName: "Chart: gap decomposition",
  }, chartText));
  note(s, [
    "[0:57–1:25] WHERE THE GAP COMES FROM — EXECUTIVES + DATA LEADER",
    "Left: Houston $183,343, LA $153,686, New York $137,000, Chicago $112,709.",
    "Right: each city's gap to Houston split exactly into a volume part and a per-trip part (midpoint method; the two parts add to the gap to the penny).",
    "New York runs MORE trips than Houston (4,836 vs 4,432) — that's the +$14,079 volume bar — but collects $28.33 per trip vs $41.37, a −$60,422 per-trip effect.",
    "LA is the mirror image: the highest revenue per trip ($42.93) but the fewest trips; its gap is volume.",
    "Chicago trails on both, mostly per trip (−$54,849 of −$70,635).",
  ]);
}

// 4. Why: same price list, different trip length
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Same price list in every city: trip length decides revenue per trip", { placeholder: "title" });
  const bandLabels = ["0-5", "5-10", "10-15", "15-20", "20-25", "25-30", "30-35"];
  const series = Object.keys(CITY).map((c) => ({ name: c, labels: bandLabels.map((b) => b + " km"),
    values: bandLabels.map((b) => +(+bands.find((r) => r.city === c && r.distance_band_km === b).avg_collected_per_trip).toFixed(2)) }));
  s.addChart(pres.charts.LINE, series, Object.assign({
    x: 0.6, y: 1.5, w: 7.7, h: 5.2, chartColors: Object.values(CITY), lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    showTitle: true, title: "Collected revenue per trip by trip length — the four city lines sit on top of each other",
    valAxisLabelFormatCode: "$#,##0", valGridLine: grid(), catGridLine: { style: "none" }, showLegend: true, legendPos: "b",
    showValAxisTitle: true, valAxisTitle: "$ per trip", showCatAxisTitle: true, catAxisTitle: "Trip distance band",
    valAxisTitleFontFace: "+mn-lt", catAxisTitleFontFace: "+mn-lt", valAxisTitleColor: "5B6170", catAxisTitleColor: "5B6170", valAxisTitleFontSize: 11, catAxisTitleFontSize: 11,
    objectName: "Chart: revenue per trip by distance band",
  }, chartText));
  card(s, 8.6, 1.5, 4.1, 1.55, HEX.tint, "Formula card");
  txt(s, [
    { text: "One fare formula", options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } },
    { text: "$2.50 + $1.10/km + $0.20/min, × surge. " + fareMismatch + " mismatches in " + int(fareTrips) + " trips.", options: { fontSize: 14, color: C.text1 } },
  ], { x: 8.85, y: 1.65, w: 3.6, h: 1.3, objectName: "Formula text" });
  card(s, 8.6, 3.25, 4.1, 3.45, HEX.tint, "Short trip card");
  const sRows = ["Chicago", "New York", "Houston", "Los Angeles"].map((c) => [c, byCity[c].avg_distance_km, shortShare[c]]);
  txt(s, [{ text: "Trip mix is the difference", options: { bold: true, fontSize: 16, color: C.text2 } }], { x: 8.85, y: 3.4, w: 3.6, h: 0.4, objectName: "Mix heading" });
  table(s, ["City", "Avg km", "Trips < 10 km"], sRows.map((r) => [r[0], num(r[1], 1), pct1(r[2])]), { x: 8.85, y: 3.9, w: 3.6, colW: [1.5, 0.9, 1.2], fontSize: 13, name: "Table: trip mix" });
  txt(s, "Chicago and New York run far more short trips, so the $2.50 base and per-km charge add up to less per ride.", { x: 8.85, y: 5.65, w: 3.6, h: 0.95, fontSize: 13, color: C.text1, objectName: "Mix note" });
  note(s, [
    "[1:25–2:02] WHY — EXECUTIVES + PARTNERS",
    "The obvious guess is that some cities charge more. They don't: all 20,000 trips follow $2.50 + $1.10/km + $0.20/min, times surge — zero mismatches.",
    "Hold trip length constant and the four city lines sit on top of each other. A 20–25 km trip earns about $43–45 in every city.",
    "What differs is the mix: about 45% of Chicago trips and 41% of New York trips are under 10 km, vs 25% in Houston and 11% in LA. Average trip: ~22 km Houston/LA vs ~14 km NY/Chicago.",
    "PARTNER takeaway: the lever in NY and Chicago is trip mix — airport and cross-town rides — not price.",
  ]);
}

// 5. How we know: model ladder
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("How we know: the city premium disappears once distance and surge are in the model", { placeholder: "title" });
  const cities = ["Houston", "Los Angeles", "New York"];
  const get = (m, c) => +(+coefs.find((r) => r.model === m && r.term === "city_" + c).coef).toFixed(2);
  s.addChart(pres.charts.BAR, ["A", "B", "C"].map((m, i) => ({ name: ["Model A: city only", "Model B: + distance + surge", "Model C: + distance × surge"][i], labels: cities, values: cities.map((c) => get(m, c)) })), Object.assign({
    x: 0.6, y: 1.5, w: 7.0, h: 5.2, barDir: "col", barGrouping: "clustered", chartColors: ["9C9C9C", "14213D", "E8641E"],
    showTitle: true, title: "Extra $ per trip vs Chicago, by model", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$0.00",
    valAxisLabelFormatCode: "$0", valGridLine: grid(), catGridLine: { style: "none" }, showLegend: true, legendPos: "b",
    objectName: "Chart: city coefficients by model",
  }, chartText));
  table(s, ["Model", "Predictors", "R²", "Test R²", "RMSE"], [
    ["A", "City", num(fitBy.A.r2, 3), num(fitBy.A.test_r2, 3), money2(fitBy.A.rmse)],
    ["B", "City + distance + surge", num(fitBy.B.r2, 3), num(fitBy.B.test_r2, 3), money2(fitBy.B.rmse)],
    [{ text: "C (final)", options: { bold: true } }, "B + distance × surge", { text: num(fitBy.C.r2, 3), options: { bold: true } }, { text: num(fitBy.C.test_r2, 3), options: { bold: true } }, money2(fitBy.C.rmse)],
  ], { x: 7.9, y: 1.5, w: 4.8, colW: [0.85, 1.85, 0.65, 0.75, 0.7], fontSize: 12, align: ["left", "left", "right", "right", "right"], name: "Table: model fit" });
  txt(s, [
    { text: "Method", options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } },
    { text: "OLS solved by hand from the normal equations; HC3 robust standard errors", options: { bullet: true, fontSize: 14, breakLine: true } },
    { text: "Predictors known when a ride is requested; fare, duration and payment status excluded as leakage", options: { bullet: true, fontSize: 14, breakLine: true } },
    { text: "80/20 train/test split (seed 42): typical error about $8 on 3,365 unseen trips", options: { bullet: true, fontSize: 14, breakLine: true } },
    { text: "Nested F-tests A→B and B→C: p < 0.0001", options: { bullet: true, fontSize: 14 } },
  ], { x: 7.9, y: 3.3, w: 4.8, h: 3.4, color: C.text1, paraSpaceAfter: 6, objectName: "Method notes" });
  note(s, [
    "[2:02–2:47] HOW WE KNOW — DATA LEADER",
    "Model A, city only: R² 0.066. Houston looks $13.04 and LA $14.60 richer per trip than Chicago.",
    "Model B adds distance and surge: R² jumps to 0.811 and those premiums collapse to −$0.23 and +$0.63.",
    "Model C adds distance × surge because surge multiplies the whole fare: R² 0.903, test R² 0.906 on 3,365 trips it never saw, RMSE $8.34.",
    "The small LA (+$0.77) and NY (+$0.49) terms left in Model C most likely come from minutes per km — duration is in the fare but deliberately left out as a predictor because it's only known after the ride.",
    "Rigor notes: OLS from the normal equations by hand, HC3 robust SEs, nested F-tests p < 0.0001. Distance is treated as a proxy for the upfront route estimate (r = 0.94 with straight-line pickup-to-dropoff distance).",
    "EXEC translation if asked: 'Once you account for how far people ride, every city earns the same per ride.'",
  ]);
}

// 6. Rigor: what we ruled out, how we checked
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("What we ruled out, and how we checked every number", { placeholder: "title" });
  const cities = Object.keys(CITY);
  const rb = Object.fromEntries(rates.map((r) => [r.city, r]));
  s.addChart(pres.charts.BAR, [{ name: "Payment failed or refunded", labels: cities, values: cities.map((c) => +(100 * +rb[c].fail_rate).toFixed(1)) }], Object.assign({
    x: 0.6, y: 1.5, w: 3.6, h: 3.0, barDir: "col", chartColors: cities.map((c) => CITY[c]), showTitle: true, title: "Payment failed/refunded (%)",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 5, valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false,
    catAxisLabelFontSize: 10, objectName: "Chart: payment failure rate",
  }, chartText, { catAxisLabelFontSize: 10 }));
  s.addChart(pres.charts.BAR, [{ name: "Cancelled", labels: cities, values: cities.map((c) => +(100 * +rb[c].cancel_rate).toFixed(1)) }], Object.assign({
    x: 4.4, y: 1.5, w: 3.6, h: 3.0, barDir: "col", chartColors: cities.map((c) => CITY[c]), showTitle: true, title: "Requests cancelled (%)",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 20, valGridLine: grid(), catGridLine: { style: "none" }, showLegend: false,
    objectName: "Chart: cancellation rate",
  }, chartText, { catAxisLabelFontSize: 10 }));
  txt(s, [
    { text: "Neither differs meaningfully by city. ", options: { bold: true } },
    { text: "Chi-square: payment p = " + num(R.chi2_payment.p, 3) + ", cancellation p = " + num(R.chi2_cancel.p, 3) + "; Cramér's V < 0.02 for both. This is the full population, so the tiny effect sizes matter more than the p-values." },
  ], { x: 0.6, y: 4.75, w: 7.4, h: 1.0, fontSize: 14, color: C.text1, objectName: "Chi-square note" });
  txt(s, "Limits: revenue is gross fares, not profit · distance stands in for the upfront route estimate · 30 months of data · driver supply is an association, not proven cause", { x: 0.6, y: 5.85, w: 7.4, h: 0.8, fontSize: 13, italic: true, color: C.text1, objectName: "Limits note" });
  const checks = [
    ["Instructor baseline reproduced", "16,827 trips · $35.93 mean fare · $26.44 SD"],
    ["52 / 52 automated checks pass", "SQL, regression and chi-square recomputed a second way"],
    ["25 / 25 planning numbers match", "plus 3 headline numbers rebuilt with plain Python loops"],
    ["Blind Devil's Advocate", "Recomputed every number without seeing the analysis; caught the 'they charge more' error"],
  ];
  checks.forEach((c, i) => {
    const y = 1.5 + i * 1.3;
    card(s, 8.3, y, 4.4, 1.15, HEX.tint, "Check card " + (i + 1));
    s.addShape(pres.shapes.OVAL, { x: 8.5, y: y + 0.32, w: 0.5, h: 0.5, fill: { color: C.accent3 }, line: { type: "none" }, objectName: "Check badge " + (i + 1) });
    txt(s, "✓", { x: 8.5, y: y + 0.32, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle", objectName: "Check mark " + (i + 1) });
    txt(s, [{ text: c[0], options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } }, { text: c[1], options: { fontSize: 12, color: C.text1 } }],
      { x: 9.15, y: y + 0.15, w: 3.4, h: 0.9, objectName: "Check text " + (i + 1) });
  });
  note(s, [
    "[2:47–3:30] RIGOR — DATA LEADER",
    "What we ruled out: payment failures (2.5–2.9%) and cancellations (14.3–15.8%) are the same across cities. Chi-square p = 0.586 and p = 0.071, Cramér's V under 0.02. Since this is the full population, I lead with effect sizes, not p-values.",
    "How we checked: reproduced the instructor baseline first (16,827 trips, $35.93 mean, $26.44 SD); 52/52 automated checks; 25/25 planning numbers re-run; and a blind Devil's Advocate agent that recomputed everything without seeing the pipeline. It caught my first wrong story — that NY and Chicago charge more per km.",
    "Limits to be upfront about: gross revenue, not profit (no cost or driver-pay data); distance is a proxy for the route estimate; 30 months; driver supply is an association.",
    "Row-flow: 20,000 trips → 16,827 completed (3,173 dropped: 2,966 cancelled, 207 in progress); every join drops 0 rows. Appendix A1.",
  ]);
}

// 7. Next steps (partner)
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Next steps: a 90-day plan with owners and measures", { placeholder: "title" });
  const rows = [
    ["Days 1–30", "Pilot airport and cross-town promotions to lift average trip length", "New York, Chicago", "Marketing + partner ops", "Avg km per trip; $ per trip"],
    ["Days 1–30", "Driver retention and onboarding push", "Houston, Los Angeles", "Driver operations", "Active drivers; trips per driver"],
    ["Days 31–60", "Read the pilot against matched zones; scale what works", "New York, Chicago", "BI + marketing", "$ per trip vs control zones"],
    ["Days 31–60", "Keep one price list; A/B test any price change before rollout", "All cities", "Pricing", "$ per trip; cancellation rate"],
    ["Days 61–90", "Add driver-pay and cost data to move from revenue to profit", "All cities", "Data / BI", "Margin per trip by city"],
    ["Ongoing", "Review the KPIs monthly on the live dashboard", "All cities", "BI", "Revenue, km/trip, drivers"],
  ];
  table(s, ["When", "Action", "Where", "Owner", "Measure"], rows, { x: 0.6, y: 1.5, w: 8.6, colW: [1.1, 3.4, 1.45, 1.4, 1.25], fontSize: 12, rowH: 0.6, align: ["left", "left", "left", "left", "left"], name: "Table: 90-day plan" });
  card(s, 9.5, 1.5, 3.2, 5.2, HEX.tint, "Driver value card");
  txt(s, [{ text: "What one active driver is worth", options: { bold: true, fontSize: 16, color: C.text2, breakLine: true } },
    { text: "Collected revenue per active driver, Jan 2022–Jun 2024", options: { fontSize: 12, color: C.text1 } }], { x: 9.75, y: 1.65, w: 2.75, h: 0.95, objectName: "Driver value heading" });
  ["Los Angeles", "Houston", "New York", "Chicago"].forEach((c, i) => {
    const y = 2.75 + i * 0.95;
    txt(s, money0(revPerDriver[c]), { x: 9.75, y, w: 2.75, h: 0.5, fontSize: 28, bold: true, color: CITY[c] === "F2A600" ? "B07A00" : CITY[c], fontFace: "Arial", objectName: "Driver value " + c });
    txt(s, c + " · " + num(drivers.find((d) => d.city === c).trips_per_active_driver, 1) + " trips per driver", { x: 9.75, y: y + 0.5, w: 2.75, h: 0.35, fontSize: 12, color: C.text1, objectName: "Driver label " + c });
  });
  note(s, [
    "[3:30–4:12] NEXT STEPS — PARTNERS",
    "Days 1–30: pilot airport and cross-town promotions in New York and Chicago to lift average trip length; start a driver retention and onboarding push in Houston and LA.",
    "Days 31–60: read the pilot against matched control zones and scale what works; keep one price list and A/B test any price change before rollout.",
    "Days 61–90: add driver-pay and cost data so the next review is about profit, not just revenue.",
    "Ongoing: monthly KPI review on the live dashboard — revenue, km per trip, active drivers.",
    "Why driver retention matters: over the 30 months, each active driver brought in about $1,950–$1,970 in Houston and LA and about $1,390–$1,400 in NY and Chicago. Every city runs about 46–49 trips per active driver.",
    "Owners in the table are suggested roles, not commitments — confirm them with the partner team.",
  ]);
}

// 8. Stewardship
{
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Presentation" });
  s.addText("Stewardship: invest where it bears fruit, price with one honest balance", { placeholder: "title" });
  const cols = [
    ["Invest where it bears fruit", "Matthew 25:14–30, the Parable of the Talents", "This analysis shows where the next dollar of effort actually pays: trip mix in New York and Chicago, driver supply in Houston and LA.", "accent1"],
    ["One honest balance", "Proverbs 11:1", "Every rider in every city pays by the same rule: zero fare mismatches in 20,000 trips. Growth should come from serving riders better, not from charging some cities more.", "accent2"],
    ["People behind the trips", "Caring for drivers' livelihoods", "Each active driver carries about 46–49 trips. Grow by giving drivers more good trips, not by squeezing them.", "accent3"],
  ];
  cols.forEach((c, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 4.9, HEX.tint, "Stewardship card " + (i + 1));
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.9, w: 0.7, h: 0.7, fill: { color: C[c[3]] }, line: { type: "none" }, objectName: "Stewardship badge " + (i + 1) });
    txt(s, String(i + 1), { x: x + 0.3, y: 1.9, w: 0.7, h: 0.7, fontSize: 22, bold: true, color: C.background1, align: "center", valign: "middle", objectName: "Stewardship number " + (i + 1) });
    txt(s, [{ text: c[0], options: { bold: true, fontSize: 20, color: C.text2, breakLine: true } }, { text: c[1], options: { italic: true, fontSize: 14, color: C.text1 } }], { x: x + 0.3, y: 2.85, w: 3.3, h: 1.1, objectName: "Stewardship heading " + (i + 1) });
    txt(s, c[2], { x: x + 0.3, y: 4.05, w: 3.3, h: 2.2, fontSize: 15, color: C.text1, objectName: "Stewardship body " + (i + 1) });
  });
  note(s, [
    "[4:12–4:37] STEWARDSHIP",
    "The Parable of the Talents is about putting resources where they bear fruit — that's what this analysis does.",
    "Proverbs 11:1: a false balance is an abomination to the Lord. It was good to find one transparent fare formula: riders in every city pay by the same rule.",
    "And behind every trip is a driver earning a living, so growth should come from more good trips for them, not from squeezing them.",
  ]);
}

// 9. Close
{
  const s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Presentation" });
  s.addText("Houston wins on longer trips, not higher prices", { placeholder: "title" });
  s.addText("Decision: grow trip length in New York and Chicago, protect driver supply in Houston and LA, keep one price list.\nQuestions?  ·  Code, data and AI disclosure: github.com/connorace67/bju-bus-310-template-repo", { placeholder: "body" });
  note(s, [
    "[4:37–5:00] CLOSE",
    "Houston collects the most — $183,343 — and about three-quarters of the gap to it is lower revenue per trip, driven by shorter trips, not different prices.",
    "Decision: grow trip length in New York and Chicago, protect driver supply in Houston and LA, keep one honest price list.",
    "Thank you — happy to take questions. (Q&A backup: the separate appendix file, BUS310_Appendix_Data_Tables.pptx, holds every table and chart, A1–A11.)",
  ]);
}

}

if (MODE !== "main") {
// ================= APPENDIX =================
pres.addSection({ title: "Appendix" });
{
  const s = pres.addSlide({ masterName: "Section Dark", sectionTitle: "Appendix" });
  s.addText("Appendix: every table and chart", { placeholder: "title" });
  s.addText("A1 data pipeline · A2 revenue and drivers · A3 gap decomposition · A4 distance bands · A5 fare formula · A6–A8 regression · A9–A11 chi-square and rates", { placeholder: "body" });
  note(s, ["Backup for Q&A. Not presented live."]);
}

// A1 pipeline + baseline
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A1 · Baseline reproduced and row flow: no row lost to a join", { placeholder: "title" });
  const b = R.instructor_baseline;
  table(s, ["Instructor baseline", "Target", "Reproduced", "Result"], b.checks.map((c) => [c.check, c.check.startsWith("Completed") ? int(c.target) : money2(c.target), c.check.startsWith("Completed") ? int(c.reproduced) : "$" + (+c.reproduced).toFixed(4), c.result]),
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
    fit.map((f) => [f.model, int(f.n), num(f.r2, 4), num(f.adj_r2, 4), money2(f.rmse), num(f.test_r2, 4), money2(f.test_rmse)]),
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
  table(s, ["City", "Outcome", "Observed", "Expected", "(O − E)² / E"], chiPay.map((r) => [r.city, r.outcome, int(r.observed), num2c(r.expected), num(r.contribution, 4)]),
    { x: 0.6, y: 1.5, w: 7.6, colW: [1.7, 1.9, 1.3, 1.3, 1.4], fontSize: 13, align: ["left", "left", "right", "right", "right"], name: "Table: chi-square payment" });
  const P = R.chi2_payment;
  card(s, 8.6, 1.5, 4.1, 3.0, HEX.tint, "Chi-square payment summary card");
  txt(s, [{ text: "Not significant", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "χ² = " + num(P.chi2, 3) + ", df = " + P.df + ", p = " + num(P.p, 3), options: { fontSize: 15, breakLine: true } },
    { text: "Cramér's V = " + num(P.cramers_v, 4), options: { fontSize: 15, breakLine: true } },
    { text: "Smallest expected count " + num(P.min_expected, 1) + " (all > 5)", options: { fontSize: 15 } }], { x: 8.85, y: 1.7, w: 3.6, h: 2.6, color: C.text1, objectName: "Chi-square payment summary" });
  note(s, ["Expected = row total × column total ÷ n, computed by hand. Source: data/chi2_payment_table.csv."]);
}

// A10 chi-square cancel + by party
{
  const s = pres.addSlide({ masterName: "Appendix", sectionTitle: "Appendix" });
  s.addText("A10 · Chi-square: cancellation × city (completed + cancelled requests)", { placeholder: "title" });
  table(s, ["City", "Outcome", "Observed", "Expected", "(O − E)² / E"], chiCan.map((r) => [r.city, r.outcome, int(r.observed), num2c(r.expected), num(r.contribution, 4)]),
    { x: 0.6, y: 1.5, w: 7.6, colW: [1.7, 1.9, 1.3, 1.3, 1.4], fontSize: 13, align: ["left", "left", "right", "right", "right"], name: "Table: chi-square cancellation" });
  const K = R.chi2_cancel;
  card(s, 8.6, 1.5, 4.1, 2.4, HEX.tint, "Chi-square cancellation summary card");
  txt(s, [{ text: "Not significant at α = 0.05", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "χ² = " + num(K.chi2, 3) + ", df = " + K.df + ", p = " + num(K.p, 3), options: { fontSize: 15, breakLine: true } },
    { text: "Cramér's V = " + num(K.cramers_v, 4), options: { fontSize: 15 } }], { x: 8.85, y: 1.7, w: 3.6, h: 2.0, color: C.text1, objectName: "Chi-square cancellation summary" });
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

}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
