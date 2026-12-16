// Quick expense, linked to the app "ההוצאות שלי": a daily scheduled task writes the app's month (data.json),
// and the widget adds what you tap here. A tap stays in the widget until the same expense shows up in the app.
const APP_CATS = ["סופר", "אוכל בחוץ", "תחבורה ודלק", "דיור וחשבונות", "מנויים", "ספורט ובריאות", "בילויים", "קניות", "לימודים וקורסים", "שונות"]
  .map((name, i) => ({ id: "c" + i, name }));
const AMOUNTS = [5, 10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500, 1000];
const START = 5; // ₪50

const P = (light, dark) => ({ light, dark });
const GROUND = P("#2438E0", "#16207F"), INK = "#FFFFFF", SOFT = "#FFFFFFD9", KEY = "#FFD60A", KEYINK = "#14143C";
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };

const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayKey = (ms, tz) => formatOf("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(ms));
const monthName = (ms, tz) => formatOf("he-IL", { timeZone: tz, month: "long" }).format(new Date(ms));
const dayLabel = d => formatOf("he-IL", { timeZone: "UTC", day: "numeric", month: "short" }).format(new Date(d + "T12:00:00Z"));
const money = n => "₪" + Math.round(n).toLocaleString("en-US");
const totalOf = items => items.reduce((s, e) => s + e.a, 0);
const short = name => String(name).split(" ")[0];

// What the app has: its categories, and its items of this month.
const cats = ctx => (ctx.state.feed?.cats?.length ? ctx.state.feed.cats : APP_CATS);
const catOf = (ctx, id) => cats(ctx).find(c => c.id === id) ?? { id, name: "לא מסווג" };
const month = ctx => dayKey(ctx.now, ctx.timeZone).slice(0, 7);
const appItems = ctx => (ctx.state.feed && ctx.state.feed.month === month(ctx) ? ctx.state.feed.items : []);
const localItems = ctx => ctx.state.log.filter(e => e.m === month(ctx)).map(e => ({ c: e.c, a: e.a, d: e.d ?? dayKey(e.t, ctx.timeZone), w: true }));
const allItems = ctx => [...appItems(ctx), ...localItems(ctx)].sort((x, y) => (x.d < y.d ? 1 : x.d > y.d ? -1 : (x.w ? -1 : 1)));
// Keys: the app's categories, most used this month first. They move only when the app's data comes, never after a tap.
const keyCats = (ctx, n) => {
  const app = appItems(ctx), sum = id => totalOf(app.filter(e => e.c === id));
  return cats(ctx).map((c, i) => ({ c, s: sum(c.id), i })).sort((x, y) => y.s - x.s || x.i - y.i).slice(0, n).map(x => x.c);
};
const amountOf = ctx => AMOUNTS[ctx.state.i] ?? AMOUNTS[START];
const stale = ctx => ctx.state.feed && ctx.now - Date.parse(ctx.state.feed.at) > 1.5 * 86400000;

const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: INK, lineLimit: 1, ...o });
const second = (s, font = 15, o = {}) => t(s, font, "regular", { color: SOFT, ...o });

const label = ctx => stale(ctx)
  ? second("עודכן " + dayKey(Date.parse(ctx.state.feed.at), ctx.timeZone).slice(5).split("-").reverse().join("/"), 15, LEFT)
  : second("הוצאות " + monthName(ctx.now, ctx.timeZone), 15, LEFT);
const hero = (ctx, total, font) => VStack({ align: "leading", spacing: 2, ...LEFT }, label(ctx),
  t(money(total), font, "bold", { contentTransition: "numericText", accentable: true, privacy: true, minScale: 0.7, ...LEFT }));

const ring = { color: INK, width: 32, height: 32, border: { color: { color: INK, opacity: 0.45 }, width: 1 }, clip: "circle" };
const round = (icon, lbl, action, hidden) => Button({ action, hidden }, Icon(icon, { label: lbl, font: 17, weight: "semibold", ...ring }));
const stepper = ctx => HStack({ spacing: 8 },
  round("minus", "סכום קטן יותר", "less", ctx.state.i <= 0),
  t(money(amountOf(ctx)), 20, "bold", { width: 64, textAlign: "center", contentTransition: "numericText", monospacedDigit: true }),
  round("plus", "סכום גדול יותר", "more", ctx.state.i >= AMOUNTS.length - 1));
const undo = (ctx, size = 32) => Button({ action: "undo", hidden: ctx.state.log.length === 0 },
  Icon("arrow-bend-up-left", { label: "ביטול ההוצאה האחרונה מהווידג'ט", font: 17, weight: "semibold", ...ring, width: size, height: size }));
const key = (ctx, c, h) => Button({ action: "add", args: { c: c.id } },
  t(short(c.name), 15, "semibold", { color: KEYINK, maxWidth: "infinity", height: h, background: KEY, cornerRadius: 12, padding: { horizontal: 12 } }));
// Small and medium show a few keys at a time: "more" turns to the next ones, so every category can be reached.
const pageOf = ctx => (ctx.state.pg?.[ctx.family] ?? 0);
const keyPage = (ctx, size) => { const all = keyCats(ctx, 99), n = Math.ceil(all.length / size), p = pageOf(ctx) % n; return all.slice(p * size, p * size + size); };
const more = (ctx, size) => Button({ action: "next" }, Icon("caret-left", { label: "קטגוריות נוספות", font: 17, weight: "semibold", ...ring, width: size, height: size }));
const moreKey = h => Button({ action: "next" }, HStack({ spacing: 6, maxWidth: "infinity", height: h, border: { color: KEY, width: 2 }, cornerRadius: 12 },
  Icon("caret-left", { font: 17, weight: "semibold", color: INK }), t("עוד", 15, "semibold", { padding: { trailing: 4 } })));
// A grid of keys: as many categories as fit, and "more" in the last cell when there are others.
const keys = (ctx, cols, rowsN, h) => {
  const size = cols * rowsN, all = keyCats(ctx, 99);
  const list = all.length <= size ? all.map(c => key(ctx, c, h)) : [...keyPage(ctx, size - 1).map(c => key(ctx, c, h)), moreKey(h)];
  const rows = [];
  for (let i = 0; i < list.length; i += cols) rows.push(HStack({ spacing: 8 }, list.slice(i, i + cols)));
  return VStack({ spacing: 8 }, rows);
};
const top = (ctx, total, font) => HStack({ spacing: 12, align: "center" }, hero(ctx, total, font), stepper(ctx));
// The month as one bar: a yellow piece for each category, as wide as its share. Empty, it is a faint track.
const shares = (ctx, items, w, h = 8) => {
  const total = totalOf(items), sums = cats(ctx).map(c => totalOf(items.filter(e => e.c === c.id))).filter(v => v > 0).sort((a, b) => b - a);
  const room = w - 2 * Math.max(0, sums.length - 1);
  return ZStack({ align: "leading", width: w, height: h, clip: "capsule", privacy: true },
    Capsule({ fill: { color: INK, opacity: 0.18 } }),
    HStack({ spacing: 2 }, sums.map((v, i) => Rectangle({ fill: { color: KEY, opacity: Math.max(0.45, 1 - i * 0.15) }, width: Math.max(2, room * v / total), height: h }))));
};

function recent(ctx, items, avail) {
  const h = Math.max(32, Math.floor((avail - 32) / 3) - 1);
  const head = Header({ height: 32, padding: { trailing: 40 } }, t(items.length ? items.length + " הוצאות החודש" : "הוצאות אחרונות", 17, "semibold", { ...LEFT, minScale: 0.8 }));
  const body = items.length
    ? List({ id: "recent", spacing: 0 }, head, items.slice(0, 40).map(e => HStack({ spacing: 8, height: h, maxWidth: "infinity" },
        t(short(catOf(ctx, e.c).name), 15, "semibold", { width: 96, frameAlign: "leading" }), second(dayLabel(e.d), 15, { maxWidth: "infinity", frameAlign: "leading" }),
        Icon("hourglass", { label: "רק בווידג'ט, עוד לא באפליקציה", font: 15, color: SOFT, hidden: !e.w }),
        t(money(e.a), 15, "semibold", { privacy: true, monospacedDigit: true, width: 72, frameAlign: "trailing" }))))
    : VStack({ spacing: 6, ...FULL, frameAlign: "topLeading" }, t("הוצאות אחרונות", 17, "semibold", { ...LEFT, height: 32 }),
        second("עוד אין הוצאות החודש", 15, LEFT), Spacer({ minLength: 0 }));
  return ZStack({ align: "topTrailing", ...FULL }, body, undo(ctx));
}

function byCategory(ctx, items, width, n = 6) {
  const sums = cats(ctx).map(c => ({ c, v: totalOf(items.filter(e => e.c === c.id)) })).sort((a, b) => b.v - a.v).slice(0, n);
  const max = Math.max(1, sums[0]?.v ?? 0), w = width - 40 - 200;
  return VStack({ spacing: 6, ...LEFT },
    t("לפי קטגוריה", 17, "semibold", { ...LEFT, height: 28 }),
    sums.map(({ c, v }) => HStack({ spacing: 8, height: 20 },
      t(short(c.name), 15, "semibold", { width: 88, frameAlign: "leading" }),
      ZStack({ align: "leading", width: w, height: 8 }, Capsule({ fill: { color: INK, opacity: 0.18 } }), Capsule({ fill: KEY, width: Math.max(8, w * v / max), hidden: v === 0, privacy: true })),
      t(money(v), 15, "regular", { color: SOFT, width: 88, frameAlign: "trailing", monospacedDigit: true, privacy: true }))));
}

widget = {
  layout: 2,
  initialState: { i: START, last: "c0", log: [], feed: null, pg: {} },
  refreshMinutes: 720,
  timeline(ctx) { return Array.from({ length: 3 }, (_, i) => { const d = new Date(ctx.now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; }); },
  async load(ctx) {
    const d = storage.get("data", null);
    if (!d || typeof d !== "object" || typeof d.month !== "string") return;
    const feedCats = (Array.isArray(d.cats) ? d.cats : []).filter(c => c && typeof c.id === "string" && typeof c.name === "string").map(c => ({ id: c.id, name: c.name }));
    const items = (Array.isArray(d.items) ? d.items : []).filter(e => e && typeof e.c === "string" && typeof e.a === "number" && typeof e.d === "string").map(e => ({ c: e.c, a: e.a, d: e.d }));
    ctx.state.feed = { at: typeof d.at === "string" ? d.at : new Date(ctx.now).toISOString(), month: d.month, cats: feedCats, items };
    // An expense tapped here and since entered in the app (same category, amount and day) leaves the widget's own list.
    const left = items.slice();
    ctx.state.log = ctx.state.log.filter(e => {
      const day = e.d ?? dayKey(e.t, ctx.timeZone);
      const k = left.findIndex(x => x.c === e.c && x.a === e.a && x.d === day);
      if (k < 0) return true;
      left.splice(k, 1); return false;
    });
  },
  actions: {
    add(ctx, args) {
      const c = cats(ctx).some(x => x.id === args?.c) ? args.c : ctx.state.last;
      const d = dayKey(ctx.now, ctx.timeZone), m = d.slice(0, 7), prev = dayKey(ctx.now - 32 * 86400000, ctx.timeZone).slice(0, 7);
      ctx.state.log = ctx.state.log.filter(e => e.m >= prev).slice(-300);
      ctx.state.log.push({ t: ctx.now, m, d, c, a: amountOf(ctx) });
      ctx.state.last = c;
    },
    undo(ctx) { ctx.state.log.pop(); },
    next(ctx) { ctx.state.pg = { ...(ctx.state.pg ?? {}), [ctx.family]: pageOf(ctx) + 1 }; },
    less(ctx) { ctx.state.i = Math.max(0, (ctx.state.i ?? START) - 1); },
    more(ctx) { ctx.state.i = Math.min(AMOUNTS.length - 1, (ctx.state.i ?? START) + 1); },
  },
  leftOut: { small: ["less", "more"] },
  render(ctx) {
    const f = ctx.family, items = allItems(ctx), total = totalOf(items);
    const root = { containerBackground: { linear: [GROUND, GROUND] }, tint: KEY, color: INK, lineGap: 3, padding: 4, ...FULL };
    if (f === "small") {
      const c = keyPage(ctx, 1)[0];
      return VStack({ ...root, align: "leading", spacing: 0 },
        hero(ctx, total, 28), Spacer({ minLength: 8 }),
        Button({ action: "next" }, HStack({ spacing: 4, height: 32, ...LEFT }, t("ל" + short(c.name), 15, "semibold"), Icon("caret-left", { label: "קטגוריה אחרת", font: 17, weight: "semibold", color: SOFT }))), Spacer({ minLength: 4 }),
        HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } },
          Button({ action: "add", args: { c: c.id } }, HStack({ spacing: 6, maxWidth: "infinity", height: 36, background: KEY, clip: "capsule" },
            Icon("plus", { label: "הוספת הוצאה", font: 17, weight: "bold", color: KEYINK }), t(money(amountOf(ctx)), 15, "bold", { color: KEYINK, minScale: 0.7, padding: { trailing: 4 } }))),
          undo(ctx, 36)));
    }
    if (f === "medium") {
      return VStack({ ...root, align: "leading", spacing: 0 },
        top(ctx, total, 28), Spacer({ minLength: 4 }), shares(ctx, items, ctx.width - 40, 12), Spacer({ minLength: 8 }),
        HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } }, keyPage(ctx, 2).map(c => key(ctx, c, 40)), more(ctx, 40), undo(ctx, 40)));
    }
    if (f === "extraWide") {
      const col = (ctx.width - 40 - 32) / 2;
      return HStack({ ...root, spacing: 32, align: "top" },
        VStack({ spacing: 0, ...FULL }, top(ctx, total, 34), Spacer({ minLength: 12, maxHeight: 12 }), shares(ctx, items, col), Spacer({ minLength: 16 }), keys(ctx, 2, 3, 56)),
        VStack({ spacing: 16, ...FULL }, byCategory(ctx, items, col + 40, 4), recent(ctx, items, 318 - 126 - 16)));
    }
    const big = f === "extraLarge";
    return VStack({ ...root, align: "leading", spacing: 0 },
      top(ctx, total, 34), Spacer({ minLength: 8, maxHeight: 8 }), shares(ctx, items, ctx.width - 40), Spacer({ minLength: 12, maxHeight: 12 }),
      keys(ctx, 3, 2, 40), Spacer({ minLength: 12, maxHeight: 12 }),
      big ? [byCategory(ctx, items, ctx.width), Spacer({ minLength: 12, maxHeight: 12 })] : null,
      recent(ctx, items, (big ? 514 - 184 - 12 : 318) - 59 - 8 - 8 - 12 - 88 - 12));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => VStack({ spacing: 0 }, Icon("coins", { font: 17, label: "הוצאות החודש" }),
      Text(money(totalOf(allItems(ctx))), { font: 13, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true })),
    rectangular: ctx => {
      const items = allItems(ctx), last = items[0];
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text("הוצאות " + monthName(ctx.now, ctx.timeZone), { font: 15, weight: "semibold", lineLimit: 1 }),
        Text(money(totalOf(items)), { font: 15, lineLimit: 1, minScale: 0.6, privacy: true }),
        Text(last ? short(catOf(ctx, last.c).name) + " " + money(last.a) : "עוד אין הוצאות", { font: 15, color: "secondary", lineLimit: 1, minScale: 0.7, privacy: !!last }));
    },
    inline: ctx => Text("הוצאות החודש " + money(totalOf(allItems(ctx))), { lineLimit: 1, privacy: true }),
  },
};
