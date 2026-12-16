// Quick expense for the app "ההוצאות שלי", in the look of iOS: a system card, gray platters, a colored icon for each category.
// Tap the amount to type it on a keypad (in every size), then tap a category. No monthly totals are shown. A daily scheduled task writes
// the app's categories and this month's items (data.json): the keys follow the app, and an expense tapped here stays on
// the "to enter in the app" list until the same one shows up in the app.
const APP_CATS = ["סופר", "אוכל בחוץ", "תחבורה ודלק", "דיור וחשבונות", "מנויים", "ספורט ובריאות", "בילויים", "קניות", "לימודים וקורסים", "שונות"]
  .map((name, i) => ({ id: "c" + i, name }));
// Each of the app's default categories gets an icon and a color; a category added in the app gets a tag.
const LOOK = {
  c0: ["shopping-cart", "#248A3D"], c1: ["fork-knife", "#C93400"], c2: ["car", "#0071E3"], c3: ["house", "#8E5B2E"],
  c4: ["repeat", "#8944AB"], c5: ["barbell", "#D30F45"], c6: ["confetti", "#5856D6"], c7: ["shopping-bag", "#0E7C86"],
  c8: ["graduation-cap", "#3A5BC7"], c9: ["dots-three", "#6C6C70"],
};
const lookOf = id => LOOK[id] ?? ["tag", "#6C6C70"];
const AMOUNTS = [5, 10, 20, 30, 40, 50, 75, 100, 150, 200, 300, 500, 1000];
const START = 5; // ₪50 until the first typed amount
const MAX_DIGITS = 5;

const P = (light, dark) => ({ light, dark });
const GROUND = P("#FFFFFF", "#1C1C1E"), WELL = P("#F2F2F7", "#2C2C2E"), INK = P("#000000", "#FFFFFF"),
  GRAY = P("#3C3C4399", "#EBEBF599"), BLUE = P("#007AFF", "#0A84FF");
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
const amountOf = ctx => (ctx.state.amt > 0 ? ctx.state.amt : AMOUNTS[ctx.state.i] ?? AMOUNTS[START]);
// The keypad: while it is open, the digits typed so far (a text) for this size of widget.
const typing = ctx => { const v = ctx.state.kp?.[ctx.family]; return typeof v === "string" ? v : null; };
const setTyping = (ctx, v) => { ctx.state.kp = { ...(ctx.state.kp ?? {}), [ctx.family]: v }; };
const pageOf = ctx => (ctx.state.pg?.[ctx.family] ?? 0);
const keyPage = (ctx, size) => { const all = keyCats(ctx), n = Math.ceil(all.length / size), p = pageOf(ctx) % n; return all.slice(p * size, p * size + size); };
const stale = ctx => ctx.state.feed && ctx.now - Date.parse(ctx.state.feed.at) > 1.5 * 86400000;
const since = ctx => dayKey(Date.parse(ctx.state.feed.at), ctx.timeZone).slice(5).split("-").reverse().join("/");

const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: INK, lineLimit: 1, ...o });
const second = (s, font = 15, o = {}) => t(s, font, "regular", { color: GRAY, ...o });

// Round gray buttons, as iOS draws them.
const round = (icon, lbl, action, hidden, size = 32) => Button({ action, hidden },
  Icon(icon, { label: lbl, font: 17, weight: "semibold", color: INK, width: size, height: size, background: WELL, clip: "circle" }));
const undo = (ctx, size = 32, always = false) => round("arrow-bend-up-left", "ביטול ההוספה האחרונה", "undo", !always && ctx.state.log.length === 0, size);
// A category's icon on a colored disc.
const badge = (id, d = 30) => Icon(lookOf(id)[0], { font: 17, weight: "semibold", style: "fill", color: "#FFFFFF", width: d, height: d, background: lookOf(id)[1], clip: "circle" });
// A key: a gray platter with the icon and the name, side by side (wide) or stacked (tile).
const key = (ctx, c, h, stacked = false) => Button({ action: "add", args: { c: c.id } }, stacked
  ? VStack({ spacing: 4, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 }, badge(c.id), t(short(c.name), 13, "semibold"))
  : HStack({ spacing: 6, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 14, padding: { horizontal: 8 } }, badge(c.id), t(short(c.name), 15, "semibold", { ...LEFT, padding: { trailing: 4 } })));
const blank = h => Rectangle({ fill: "clear", maxWidth: "infinity", height: h, hidden: true });
const moreKey = h => Button({ action: "next" }, VStack({ spacing: 4, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 },
  Icon("dots-three", { font: 17, weight: "bold", color: BLUE, width: 30, height: 30 }), t("עוד", 13, "semibold", { color: BLUE })));
// A grid of tiles: as many categories as fit, and "more" always in the last cell when there are others. Each page keeps the same cells.
const tiles = (ctx, cols, rowsN, h) => {
  const size = cols * rowsN, all = keyCats(ctx), paged = all.length > size;
  const list = (paged ? keyPage(ctx, size - 1) : all).map(c => key(ctx, c, h, true));
  while (list.length < (paged ? size - 1 : size)) list.push(blank(h));
  if (paged) list.push(moreKey(h));
  const rows = [];
  for (let i = 0; i < list.length; i += cols) rows.push(HStack({ spacing: 8 }, list.slice(i, i + cols)));
  return VStack({ spacing: 8 }, rows);
};

// The number pad: digits on gray keys, delete, and a blue check that keeps the amount.
const digit = (d, h) => Button({ action: "type", args: { d } }, t(d, 20, "semibold", { maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 }));
const del = (ctx, h) => Button({ action: "del", hidden: !typing(ctx) }, Icon("backspace", { label: "מחיקת ספרה", font: 20, color: INK, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 }));
const ok = h => Button({ action: "ok" }, Icon("check", { label: "אישור הסכום", font: 20, weight: "bold", color: "#FFFFFF", maxWidth: "infinity", height: h, background: BLUE, cornerRadius: 10 }));
const pad = (ctx, cols, h) => {
  const cells = cols === 6
    ? [["1", "2", "3", "4", "5", "6"], ["7", "8", "9", "0", "<", "ok"]]
    : [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["<", "0", "ok"]];
  const gap = 8;
  return VStack({ spacing: gap }, cells.map(row => HStack({ spacing: gap }, row.map(c => (c === "<" ? del(ctx, h) : c === "ok" ? ok(h) : digit(c, h))))));
};

// The small size has room for 9 keys: 2 pages of them, 1–8 and "more", then 9, 0, delete, back, close and OK.
const flip = (icon, lbl, action, h) => Button({ action }, Icon(icon, { label: lbl, font: 20, weight: "bold", color: BLUE, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 }));
const close = h => Button({ action: "cancel" }, Icon("x", { label: "סגירת המקלדת", font: 20, color: INK, maxWidth: "infinity", height: h, background: WELL, cornerRadius: 10 }));
const smallPad = (ctx, h) => {
  const rows = ctx.state.kpg
    ? [[digit("9", h), digit("0", h), del(ctx, h)], [flip("arrow-right", "ספרות 1 עד 8", "back", h), close(h), ok(h)]]
    : [[digit("1", h), digit("2", h), digit("3", h)], [digit("4", h), digit("5", h), digit("6", h)], [digit("7", h), digit("8", h), flip("arrow-left", "עוד ספרות", "more", h)]];
  return VStack({ spacing: 4 }, rows.map(r => HStack({ spacing: 4 }, r)));
};

// The hero: the amount that a key adds. Closed, a tap on it opens the keypad; open, it shows the digits typed so far.
const amountLine = (ctx, font, compact = false) => {
  const v = typing(ctx);
  return v !== null
    ? HStack({ spacing: 8, ...LEFT }, t("₪" + (v || "0"), font, "bold", { color: v ? BLUE : GRAY, ...LEFT, contentTransition: "numericText", minScale: 0.7 }),
        round("x", "סגירת המקלדת", "cancel", false))
    : compact && stale(ctx)
      // Small, with old data: the day of the data takes the amount's place, as before.
      ? Button({ action: "open" }, HStack({ spacing: 6, ...LEFT, height: 32 }, Icon("clock-counter-clockwise", { label: "עודכן", font: 17, color: GRAY }),
          t(since(ctx), font, "bold", { ...LEFT, minScale: 0.7 })))
      // Small: no room for the pencil beside 5 digits, so the amount itself is blue, as a tappable value is in iOS.
      : compact
        ? Button({ action: "open" }, HStack({ spacing: 0, ...LEFT, height: 32 },
            t(money(amountOf(ctx)), font, "bold", { color: BLUE, ...LEFT, contentTransition: "numericText", minScale: 0.7 })))
      : Button({ action: "open" }, HStack({ spacing: 8, ...LEFT, height: 32 },
        t(money(amountOf(ctx)), font, "bold", { contentTransition: "numericText", accentable: true, minScale: 0.7 }),
        Icon("pencil-simple", { label: "הקלדת סכום", font: 17, weight: "semibold", color: BLUE, width: 32, height: 32, background: WELL, clip: "circle" })));
};
const top = (ctx, font) => VStack({ align: "leading", spacing: 2, ...LEFT },
  second(typing(ctx) !== null ? "הקלדת סכום" : stale(ctx) ? "עודכן " + since(ctx) : "סכום להוספה", 15, LEFT), amountLine(ctx, font));

// What was added here and is not in the app yet: to enter there.
function toEnter(ctx, avail) {
  const items = pending(ctx), k = Math.max(1, Math.min(5, Math.floor((avail - 32) / 40))), h = Math.floor((avail - 32) / k) - 1;
  const head = Header({ height: 32, padding: { trailing: 40 } }, t(items.length ? items.length + " לרשום באפליקציה" : "לרשום באפליקציה", 17, "semibold", { ...LEFT, minScale: 0.8 }));
  const body = items.length
    ? List({ id: "pending", spacing: 0 }, head, items.slice(0, 40).map(e => HStack({ spacing: 10, height: h, maxWidth: "infinity" },
        badge(e.c), t(short(catOf(ctx, e.c).name), 15, "semibold", { width: 84, frameAlign: "leading" }), second(dayLabel(e.d), 15, LEFT),
        t(money(e.a), 15, "semibold", { privacy: true, monospacedDigit: true, width: 72, frameAlign: "trailing" }))))
    : VStack({ spacing: 6, ...FULL, frameAlign: "topLeading" }, t("לרשום באפליקציה", 17, "semibold", { ...LEFT, height: 32 }),
        HStack({ spacing: 6, ...LEFT }, Icon("check-circle", { font: 17, style: "fill", color: P("#248A3D", "#30D158") }), second("הכול כבר באפליקציה", 15)), Spacer({ minLength: 0 }));
  return ZStack({ align: "topTrailing", ...FULL }, body, undo(ctx));
}

widget = {
  layout: 2,
  initialState: { i: START, last: "c0", log: [], feed: null, pg: {}, amt: null, kp: {}, kpg: 0 },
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
      // A category tapped while typing keeps the typed amount first.
      const v = typing(ctx);
      if (v !== null) { if (Number(v) > 0) ctx.state.amt = Number(v); setTyping(ctx, null); }
      const c = cats(ctx).some(x => x.id === args?.c) ? args.c : ctx.state.last;
      const d = dayKey(ctx.now, ctx.timeZone), m = d.slice(0, 7), prev = dayKey(ctx.now - 32 * 86400000, ctx.timeZone).slice(0, 7);
      ctx.state.log = ctx.state.log.filter(e => e.m >= prev).slice(-300);
      ctx.state.log.push({ t: ctx.now, m, d, c, a: amountOf(ctx) });
      ctx.state.last = c;
    },
    undo(ctx) { ctx.state.log.pop(); },
    next(ctx) { ctx.state.pg = { ...(ctx.state.pg ?? {}), [ctx.family]: pageOf(ctx) + 1 }; },
    open(ctx) { setTyping(ctx, ""); ctx.state.kpg = 0; },
    more(ctx) { ctx.state.kpg = 1; },
    back(ctx) { ctx.state.kpg = 0; },
    type(ctx, args) {
      const v = typing(ctx) ?? "", d = String(args?.d ?? "");
      if (!/^\d$/.test(d) || v.length >= MAX_DIGITS) return;
      setTyping(ctx, String(Number(v + d)) === "0" ? "" : String(Number(v + d)));
    },
    del(ctx) { const v = typing(ctx); if (v) setTyping(ctx, v.slice(0, -1)); },
    ok(ctx) { const v = Number(typing(ctx) ?? ""); if (v > 0) ctx.state.amt = v; setTyping(ctx, null); },
    cancel(ctx) { setTyping(ctx, null); },
  },
  leftOut: { small: ["next"], medium: ["next", "more", "back"], large: ["more", "back"], extraLarge: ["more", "back"] },
  render(ctx) {
    const f = ctx.family, open = typing(ctx) !== null;
    const root = { containerBackground: { linear: [GROUND, GROUND] }, tint: BLUE, color: INK, lineGap: 3, padding: 4, ...FULL };
    if (f === "small") {
      // Small: the amount (a tap opens the keypad) and undo on top, then each category as a key, 1 to a page
      // (the host turns the pages). While typing, a keypad of 4 by 3 takes the place of the keys.
      if (open) return VStack({ ...root, padding: 0, align: "leading", spacing: 4 },
        HStack({ spacing: 6, height: 20 }, t("₪" + (typing(ctx) || "0"), 17, "bold", { color: typing(ctx) ? BLUE : GRAY, ...LEFT, contentTransition: "numericText", minScale: 0.7 }),
          stale(ctx) ? second(since(ctx), 13) : null),
        smallPad(ctx, 32));
      return VStack({ ...root, align: "leading", spacing: 8 },
        HStack({ spacing: 6, height: 36 }, amountLine(ctx, 20, true), undo(ctx, 32, true)),
        List({ id: "keys", spacing: 0 }, keyCats(ctx).map(c => HStack({ height: 54, maxWidth: "infinity" }, key(ctx, c, 52, true)))));
    }
    if (f === "medium") {
      // Medium: the amount on top; below it, the categories 2 to a row (1 row to a page), or the keypad in 2 rows.
      const all = keyCats(ctx), pairs = [];
      for (let i = 0; i < all.length; i += 2) pairs.push(all.slice(i, i + 2));
      return VStack({ ...root, align: "leading", spacing: 8 },
        HStack({ spacing: 8, height: 36 }, open ? null : second(stale(ctx) ? "עודכן " + since(ctx) : "סכום", 15), amountLine(ctx, 28), open ? null : undo(ctx, 32, true)),
        open ? pad(ctx, 6, 33)
          : List({ id: "keys", spacing: 0 }, pairs.map(p => HStack({ spacing: 8, height: 54, maxWidth: "infinity" }, p.map(c => key(ctx, c, 46)), p.length < 2 ? blank(46) : null))));
    }
    if (f === "extraWide") {
      return HStack({ ...root, spacing: 32, align: "top" },
        VStack({ spacing: 0, ...FULL }, top(ctx, 34), Spacer({ minLength: 16 }), tiles(ctx, 3, 3, 64)),
        VStack({ ...FULL }, open ? [pad(ctx, 3, 64), Spacer({ minLength: 0 })] : toEnter(ctx, 318)));
    }
    const big = f === "extraLarge", room = (big ? 514 : 318) - 59 - 16;
    const body = open
      ? (big ? [pad(ctx, 3, 64), Spacer({ minLength: 16, maxHeight: 16 }), tiles(ctx, 3, 2, 64), Spacer({ minLength: 0 })] : [pad(ctx, 3, Math.floor((room - 24) / 4)), Spacer({ minLength: 0 })])
      : [tiles(ctx, 3, big ? 4 : 2, big ? 72 : 64), Spacer({ minLength: 16, maxHeight: 16 }), toEnter(ctx, (big ? 514 - 4 * 72 - 24 : 318 - 2 * 64 - 8) - 59 - 32)];
    return VStack({ ...root, align: "leading", spacing: 0 }, top(ctx, 34), Spacer({ minLength: 16, maxHeight: 16 }), body);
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
