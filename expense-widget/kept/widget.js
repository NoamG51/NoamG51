// Quick expense: pick an amount, tap a category, and the month's total grows.
// Categories mirror the expenses app (ids c0, c1, c2, c6, c7, c9), with short names for the keys.
const CATS = [
  { id: "c0", name: "סופר" }, { id: "c1", name: "אוכל" }, { id: "c7", name: "קניות" },
  { id: "c9", name: "שונות" }, { id: "c2", name: "תחבורה" }, { id: "c6", name: "בילויים" },
];
const AMOUNTS = [5, 10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500, 1000];
const START = 5; // ₪50

const P = (light, dark) => ({ light, dark });
const GROUND = P("#2438E0", "#16207F"), INK = "#FFFFFF", SOFT = "#FFFFFFD9", KEY = "#FFD60A", KEYINK = "#14143C";
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };

const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const monthKey = (ms, tz) => formatOf("en-CA", { timeZone: tz, year: "numeric", month: "2-digit" }).format(new Date(ms)).slice(0, 7);
const monthName = (ms, tz) => formatOf("he-IL", { timeZone: tz, month: "long" }).format(new Date(ms));
const dayLabel = (ms, tz) => formatOf("he-IL", { timeZone: tz, day: "numeric", month: "short" }).format(new Date(ms));
const money = n => "₪" + Math.round(n).toLocaleString("en-US");
const catOf = id => CATS.find(c => c.id === id) ?? CATS[CATS.length - 1];
const amountOf = ctx => AMOUNTS[ctx.state.i] ?? AMOUNTS[START];
const thisMonth = ctx => { const m = monthKey(ctx.now, ctx.timeZone); return ctx.state.log.filter(e => e.m === m); };
const totalOf = items => items.reduce((s, e) => s + e.a, 0);

const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: INK, lineLimit: 1, ...o });
const second = (s, font = 15, o = {}) => t(s, font, "regular", { color: SOFT, ...o });

const hero = (ctx, total, font) => VStack({ align: "leading", spacing: 2, ...LEFT },
  second("הוצאות " + monthName(ctx.now, ctx.timeZone), 15),
  t(money(total), font, "bold", { padding: { top: 0 }, contentTransition: "numericText", accentable: true, privacy: true, minScale: 0.7 }));

const round = (icon, label, action, hidden) => Button({ action, hidden },
  Icon(icon, { label, font: 17, weight: "semibold", color: INK, width: 32, height: 32, border: { color: { color: INK, opacity: 0.45 }, width: 1 }, clip: "circle" }));
const stepper = ctx => HStack({ spacing: 8 },
  round("minus", "סכום קטן יותר", "less", ctx.state.i <= 0),
  t(money(amountOf(ctx)), 20, "bold", { width: 64, textAlign: "center", contentTransition: "numericText", monospacedDigit: true }),
  round("plus", "סכום גדול יותר", "more", ctx.state.i >= AMOUNTS.length - 1));
const undo = (ctx, size = 32) => Button({ action: "undo", hidden: ctx.state.log.length === 0 },
  Icon("arrow-bend-up-left", { label: "ביטול ההוצאה האחרונה", font: 17, weight: "semibold", color: INK, width: size, height: size, border: { color: { color: INK, opacity: 0.45 }, width: 1 }, clip: "circle" }));
const key = (ctx, c, h) => Button({ action: "add", args: { c: c.id } },
  t(c.name, 15, "semibold", { label: "הוספת " + money(amountOf(ctx)) + " ל" + c.name, color: KEYINK, maxWidth: "infinity", height: h, background: KEY, cornerRadius: 12 }));
const keys = (ctx, list, cols, h) => {
  const rows = [];
  for (let i = 0; i < list.length; i += cols) rows.push(HStack({ spacing: 8 }, list.slice(i, i + cols).map(c => key(ctx, c, h))));
  return VStack({ spacing: 8 }, rows);
};
const top = (ctx, total, font) => HStack({ spacing: 12, align: "center" }, hero(ctx, total, font), stepper(ctx));
// The month as one bar: a yellow piece for each category, as large as its share. Empty, it is a faint track.
const shares = (ctx, items, total, h = 8) => {
  const sums = CATS.map(c => totalOf(items.filter(e => e.c === c.id))).filter(v => v > 0).sort((a, b) => b - a);
  return ZStack({ align: "leading", maxWidth: "infinity", height: h, clip: "capsule", privacy: true },
    Capsule({ fill: { color: INK, opacity: 0.18 } }),
    HStack({ spacing: 2, maxWidth: "infinity" }, sums.map((v, i) => Rectangle({ fill: { color: KEY, opacity: Math.max(0.45, 1 - i * 0.12) }, maxWidth: "infinity", layoutPriority: v / Math.max(1, total) }))));
};

function recent(ctx, items, h) {
  const list = items.slice().reverse();
  const head = Header({ height: 32, padding: { trailing: 40 } }, t(list.length ? list.length + " הוצאות החודש" : "הוצאות אחרונות", 17, "semibold", { ...LEFT, minScale: 0.8 }));
  const body = list.length
    ? List({ id: "recent", spacing: 0 }, head, list.slice(0, 40).map(e => HStack({ spacing: 8, height: h, maxWidth: "infinity" },
        t(catOf(e.c).name, 15, "semibold"), second(dayLabel(e.t, ctx.timeZone), 13, { fixedSize: true }), Spacer({ minLength: 4 }),
        t(money(e.a), 15, "semibold", { privacy: true, monospacedDigit: true }))))
    : VStack({ spacing: 6, ...FULL, frameAlign: "topLeading" }, t("הוצאות אחרונות", 17, "semibold", { ...LEFT, height: 32 }),
        second("עוד אין הוצאות החודש. בחר סכום ולחץ על קטגוריה.", 15, { lineLimit: 2, ...LEFT }), Spacer({ minLength: 0 }));
  return ZStack({ align: "topTrailing", ...FULL }, body, undo(ctx));
}

function byCategory(ctx, items, total) {
  const sums = CATS.map(c => ({ c, v: totalOf(items.filter(e => e.c === c.id)) })).sort((a, b) => b.v - a.v);
  const max = Math.max(1, sums[0].v), w = ctx.width - 40 - 184;
  return VStack({ spacing: 6, ...LEFT },
    t("לפי קטגוריה", 17, "semibold", { ...LEFT, height: 28 }),
    sums.map(({ c, v }) => HStack({ spacing: 8, height: 20 },
      t(c.name, 15, "semibold", { width: 80, frameAlign: "leading" }),
      ZStack({ align: "leading", width: w, height: 8 }, Capsule({ fill: { color: INK, opacity: 0.18 } }), Capsule({ fill: KEY, width: Math.max(8, w * v / max), hidden: v === 0, privacy: true })),
      t(money(v), 15, "regular", { color: SOFT, width: 80, frameAlign: "trailing", monospacedDigit: true, privacy: true }))));
}

widget = {
  layout: 2,
  initialState: { i: START, last: "c0", log: [] },
  refreshMinutes: 720,
  timeline(ctx) { return Array.from({ length: 3 }, (_, i) => { const d = new Date(ctx.now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; }); },
  actions: {
    add(ctx, args) {
      const c = CATS.some(x => x.id === args?.c) ? args.c : ctx.state.last;
      const m = monthKey(ctx.now, ctx.timeZone), prev = monthKey(ctx.now - 32 * 86400000, ctx.timeZone);
      ctx.state.log = ctx.state.log.filter(e => e.m >= prev).slice(-400);
      ctx.state.log.push({ t: ctx.now, m, c, a: amountOf(ctx) });
      ctx.state.last = c;
    },
    undo(ctx) { ctx.state.log.pop(); },
    less(ctx) { ctx.state.i = Math.max(0, (ctx.state.i ?? START) - 1); },
    more(ctx) { ctx.state.i = Math.min(AMOUNTS.length - 1, (ctx.state.i ?? START) + 1); },
  },
  leftOut: { small: ["less", "more"] },
  render(ctx) {
    const f = ctx.family, items = thisMonth(ctx), total = totalOf(items);
    const root = { containerBackground: { linear: [GROUND, GROUND] }, tint: KEY, color: INK, lineGap: 3, padding: 4, ...FULL };
    if (f === "small") {
      const c = catOf(ctx.state.last);
      return VStack({ ...root, align: "leading", spacing: 0 },
        hero(ctx, total, 28), Spacer({ minLength: 4 }),
        second(money(amountOf(ctx)) + " ל" + c.name, 15, LEFT), Spacer({ minLength: 8 }),
        HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } },
          Button({ action: "add", args: { c: c.id } }, Icon("plus", { label: "הוספת " + money(amountOf(ctx)) + " ל" + c.name, font: 17, weight: "bold", color: KEYINK, maxWidth: "infinity", height: 36, background: KEY, clip: "capsule" })),
          undo(ctx, 36)));
    }
    if (f === "medium") {
      return VStack({ ...root, align: "leading", spacing: 0 },
        top(ctx, total, 28), Spacer({ minLength: 4 }), shares(ctx, items, total, 12), Spacer({ minLength: 8 }),
        HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } }, CATS.slice(0, 4).map(c => key(ctx, c, 40)), undo(ctx, 40)));
    }
    if (f === "extraWide") {
      return HStack({ ...root, spacing: 32, align: "top" },
        VStack({ spacing: 0, ...FULL }, top(ctx, total, 34), Spacer({ minLength: 12, maxHeight: 12 }), shares(ctx, items, total), Spacer({ minLength: 16 }), keys(ctx, CATS, 2, 56)),
        VStack({ spacing: 16, ...FULL }, byCategory({ ...ctx, width: (ctx.width - 32) / 2 + 20 }, items, total), recent(ctx, items, 36)));
    }
    const big = f === "extraLarge";
    return VStack({ ...root, align: "leading", spacing: 0 },
      top(ctx, total, 34), Spacer({ minLength: 12, maxHeight: 12 }), shares(ctx, items, total), Spacer({ minLength: 16, maxHeight: 16 }),
      keys(ctx, CATS, 3, 52), Spacer({ minLength: 16, maxHeight: 16 }),
      big ? [byCategory(ctx, items, total), Spacer({ minLength: 16, maxHeight: 16 })] : null,
      recent(ctx, items, big ? 40 : 34));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => VStack({ spacing: 0 }, Icon("coins", { font: 17, label: "הוצאות החודש" }),
      Text(money(totalOf(thisMonth(ctx))), { font: 13, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true })),
    rectangular: ctx => {
      const items = thisMonth(ctx), last = items[items.length - 1];
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text("הוצאות " + monthName(ctx.now, ctx.timeZone), { font: 15, weight: "semibold", lineLimit: 1 }),
        Text(money(totalOf(items)), { font: 15, lineLimit: 1, minScale: 0.6, privacy: true }),
        Text(last ? catOf(last.c).name + " " + money(last.a) : "עוד אין הוצאות", { font: 15, color: "secondary", lineLimit: 1, minScale: 0.7, privacy: !!last }));
    },
    inline: ctx => Text("הוצאות החודש " + money(totalOf(thisMonth(ctx))), { lineLimit: 1, privacy: true }),
  },
};
