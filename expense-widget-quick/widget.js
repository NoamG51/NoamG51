// Quick expense for the app "ההוצאות שלי": pick an amount, tap a category. No monthly totals are shown.
// A daily scheduled task writes the app's categories and this month's items (data.json): the keys follow the app,
// and an expense tapped here stays on the "to enter in the app" list until the same one shows up in the app.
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
const dayLabel = d => formatOf("he-IL", { timeZone: "UTC", day: "numeric", month: "short" }).format(new Date(d + "T12:00:00Z"));
const money = n => "₪" + Math.round(n).toLocaleString("en-US");
const short = name => String(name).split(" ")[0];

const cats = ctx => (ctx.state.feed?.cats?.length ? ctx.state.feed.cats : APP_CATS);
const catOf = (ctx, id) => cats(ctx).find(c => c.id === id) ?? { id, name: "לא מסווג" };
// Keys: the app's categories, most used this month first. They move only when the app's data comes, never after a tap.
const keyCats = ctx => {
  const app = ctx.state.feed?.items ?? [], sum = id => app.filter(e => e.c === id).reduce((s, e) => s + e.a, 0);
  return cats(ctx).map((c, i) => ({ c, s: sum(c.id), i })).sort((x, y) => y.s - x.s || x.i - y.i).map(x => x.c);
};
const pending = ctx => ctx.state.log.slice().reverse().map(e => ({ c: e.c, a: e.a, d: e.d ?? dayKey(e.t, ctx.timeZone) }));
const amountOf = ctx => AMOUNTS[ctx.state.i] ?? AMOUNTS[START];
const pageOf = ctx => (ctx.state.pg?.[ctx.family] ?? 0);
const keyPage = (ctx, size) => { const all = keyCats(ctx), n = Math.ceil(all.length / size), p = pageOf(ctx) % n; return all.slice(p * size, p * size + size); };
const stale = ctx => ctx.state.feed && ctx.now - Date.parse(ctx.state.feed.at) > 1.5 * 86400000;
const label = ctx => (stale(ctx) ? "עודכן " + dayKey(Date.parse(ctx.state.feed.at), ctx.timeZone).slice(5).split("-").reverse().join("/") : "סכום להוספה");

const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: INK, lineLimit: 1, ...o });
const second = (s, font = 15, o = {}) => t(s, font, "regular", { color: SOFT, ...o });

const ring = { color: INK, width: 32, height: 32, border: { color: { color: INK, opacity: 0.45 }, width: 1 }, clip: "circle" };
const round = (icon, lbl, action, hidden, size = 32) => Button({ action, hidden }, Icon(icon, { label: lbl, font: 17, weight: "semibold", ...ring, width: size, height: size }));
const undo = (ctx, size = 32, always = false) => round("arrow-bend-up-left", "ביטול ההוספה האחרונה", "undo", !always && ctx.state.log.length === 0, size);
const more = (ctx, size) => round("caret-left", "קטגוריות נוספות", "next", false, size);
// The hero: the amount that a key adds.
const amount = (ctx, font) => VStack({ align: "leading", spacing: 2, ...LEFT }, second(label(ctx), 15, LEFT),
  t(money(amountOf(ctx)), font, "bold", { contentTransition: "numericText", accentable: true, minScale: 0.7, ...LEFT }));
const top = (ctx, font) => HStack({ spacing: 8, align: "center" },
  Icon("coins", { font: 28, style: "duotone", color: INK, fill: KEY, width: 40, height: 40, padding: { trailing: 4 } }), amount(ctx, font),
  round("minus", "סכום קטן יותר", "less", ctx.state.i <= 0), round("plus", "סכום גדול יותר", "more", ctx.state.i >= AMOUNTS.length - 1));
const key = (ctx, c, h, font = 15, pad = 12) => Button({ action: "add", args: { c: c.id } },
  t(short(c.name), font, "semibold", { color: KEYINK, maxWidth: "infinity", height: h, background: KEY, cornerRadius: 12, padding: { horizontal: pad } }));
const blank = h => Rectangle({ fill: "clear", maxWidth: "infinity", height: h, hidden: true });
const moreKey = h => Button({ action: "next" }, HStack({ spacing: 6, maxWidth: "infinity", height: h, border: { color: KEY, width: 2 }, cornerRadius: 12 },
  Icon("caret-left", { font: 17, weight: "semibold", color: INK }), t("עוד", 15, "semibold", { padding: { trailing: 4 } })));
// A grid of keys: as many categories as fit, and "more" always in the last cell when there are others. Each page keeps the same cells.
const keys = (ctx, cols, rowsN, h) => {
  const size = cols * rowsN, all = keyCats(ctx), paged = all.length > size;
  const list = (paged ? keyPage(ctx, size - 1) : all).map(c => key(ctx, c, h));
  while (list.length < (paged ? size - 1 : size)) list.push(blank(h));
  if (paged) list.push(moreKey(h));
  const rows = [];
  for (let i = 0; i < list.length; i += cols) rows.push(HStack({ spacing: 8 }, list.slice(i, i + cols)));
  return VStack({ spacing: 8 }, rows);
};

// What was added here and is not in the app yet: to enter there.
function toEnter(ctx, avail) {
  const items = pending(ctx), k = Math.max(1, Math.min(4, Math.floor((avail - 32) / 36))), h = Math.floor((avail - 32) / k) - 1;
  const head = Header({ height: 32, padding: { trailing: 40 } }, t(items.length ? items.length + " לרשום באפליקציה" : "לרשום באפליקציה", 17, "semibold", { ...LEFT, minScale: 0.8 }));
  const body = items.length
    ? List({ id: "pending", spacing: 0 }, head, items.slice(0, 40).map(e => HStack({ spacing: 8, height: h, maxWidth: "infinity" },
        t(short(catOf(ctx, e.c).name), 15, "semibold", { width: 96, frameAlign: "leading" }), second(dayLabel(e.d), 15, LEFT),
        t(money(e.a), 15, "semibold", { privacy: true, monospacedDigit: true, width: 72, frameAlign: "trailing" }))))
    : VStack({ spacing: 6, ...FULL, frameAlign: "topLeading" }, t("לרשום באפליקציה", 17, "semibold", { ...LEFT, height: 32 }),
        HStack({ spacing: 6, ...LEFT }, Icon("check-circle", { font: 17, color: KEY }), second("הכול כבר באפליקציה", 15)), Spacer({ minLength: 0 }));
  return ZStack({ align: "topTrailing", ...FULL }, body, undo(ctx));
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
    // An expense tapped here and since entered in the app (same category, amount and day) leaves the list.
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
  leftOut: { small: ["less", "more", "next"], medium: ["next"] },
  render(ctx) {
    const f = ctx.family;
    const root = { containerBackground: { linear: [GROUND, GROUND] }, tint: KEY, color: INK, lineGap: 3, padding: 4, ...FULL };
    if (f === "small") {
      // Small: the amount and undo on top, then every category as a key, 1 to a page (the host turns the pages).
      const when = stale(ctx) ? dayKey(Date.parse(ctx.state.feed.at), ctx.timeZone).slice(5).split("-").reverse().join("/") : null;
      return VStack({ ...root, align: "leading", spacing: 8 },
        HStack({ spacing: 6, height: 36 }, when ? Icon("clock-counter-clockwise", { label: "עודכן", font: 17, color: SOFT }) : null,
          t(when ?? money(amountOf(ctx)), 20, "bold", { ...LEFT, contentTransition: "numericText", accentable: true, minScale: 0.7 }), undo(ctx, 36, true)),
        List({ id: "keys", spacing: 0 }, keyCats(ctx).map(c => HStack({ height: 56, maxWidth: "infinity" }, key(ctx, c, 48)))));
    }
    if (f === "medium") {
      // Medium: the amount with its buttons on top, then the categories 2 to a row, 1 row to a page (the host turns the pages).
      const when = stale(ctx) ? "עודכן " + dayKey(Date.parse(ctx.state.feed.at), ctx.timeZone).slice(5).split("-").reverse().join("/") : null, all = keyCats(ctx), pairs = [];
      for (let i = 0; i < all.length; i += 2) pairs.push(all.slice(i, i + 2));
      return VStack({ ...root, align: "leading", spacing: 8 },
        HStack({ spacing: 8, height: 36 },
          when ? second(when, 15, { fixedSize: true }) : Icon("coins", { font: 28, style: "duotone", color: INK, fill: KEY, width: 36, height: 36 }),
          t(money(amountOf(ctx)), 28, "bold", { ...LEFT, contentTransition: "numericText", accentable: true, minScale: 0.7 }),
          round("minus", "סכום קטן יותר", "less", ctx.state.i <= 0), round("plus", "סכום גדול יותר", "more", ctx.state.i >= AMOUNTS.length - 1), undo(ctx, 32, true)),
        List({ id: "keys", spacing: 0 }, pairs.map(p => HStack({ spacing: 8, height: 56, maxWidth: "infinity" }, p.map(c => key(ctx, c, 48)), p.length < 2 ? blank(48) : null))));
    }
    if (f === "extraWide") {
      return HStack({ ...root, spacing: 32, align: "top" },
        VStack({ spacing: 0, ...FULL }, top(ctx, 34), Spacer({ minLength: 16 }), keys(ctx, 2, 4, 52)),
        VStack({ ...FULL }, toEnter(ctx, 318)));
    }
    const big = f === "extraLarge";
    return VStack({ ...root, align: "leading", spacing: 0 },
      top(ctx, 34), Spacer({ minLength: 16, maxHeight: 16 }),
      keys(ctx, 3, big ? 4 : 3, big ? 72 : 44), Spacer({ minLength: 16, maxHeight: 16 }),
      toEnter(ctx, (big ? 514 - 4 * 72 - 24 : 318 - 3 * 44 - 16) - 59 - 32));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => VStack({ spacing: 0 }, Icon("plus-circle", { font: 17, label: "הוספה מהירה" }),
      Text(money(amountOf(ctx)), { font: 13, weight: "semibold", lineLimit: 1, minScale: 0.6 })),
    rectangular: ctx => {
      const n = ctx.state.log.length;
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text("הוצאה מהירה", { font: 15, weight: "semibold", lineLimit: 1 }),
        Text("סכום: " + money(amountOf(ctx)), { font: 15, lineLimit: 1, minScale: 0.6 }),
        Text(n ? n + " לרשום באפליקציה" : "הכול באפליקציה", { font: 15, color: "secondary", lineLimit: 1, minScale: 0.7 }));
    },
    inline: ctx => Text(ctx.state.log.length ? ctx.state.log.length + " לרשום באפליקציה" : "הוצאה מהירה", { lineLimit: 1 }),
  },
};
