import './style.css'
import {
  checkIngredient, clues, cluesOpen, dishes, dishNames, ingredient, ingredients, MAX_TRIES, onlyDish, onlyIngredient, play, search, searchDishes, shareText, status, triesUsed, WRONG_DISH_COST,
  type Clue, type Guess, type Result,
} from './game'

const files = import.meta.glob<string>('./art/*.{webp,mp4}', { eager: true, query: '?url', import: 'default' })
const art = (name: string): string => files[`./art/${name}`] ?? ''

type Child = Node | string | false | undefined
type Props = Record<string, string | number | boolean | EventListener | undefined>
function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Props = {}, ...children: Child[]): HTMLElementTagNameMap[K] {
  const el = document.createElement(tag)
  for (const [k, v] of Object.entries(props)) {
    if (typeof v === 'function') el.addEventListener(k, v)
    else if (v !== undefined && v !== false) el.setAttribute(k, v === true ? '' : String(v))
  }
  el.append(...children.filter((c): c is Node | string => c !== false && c !== undefined))
  return el
}
const $ = <T extends HTMLElement = HTMLElement>(id: string): T => document.getElementById(id) as T

const picture = (id: string, alt = '') => h('img', { src: art(`${id}.webp`), alt, width: 400, height: 400, draggable: 'false' })
const MARK: Record<Result, string> = { green: '✓', yellow: '≈', grey: '×', win: '✓', 'wrong-dish': '×' }
const mark = (r: Result, tag: 'i' | 'span' = 'span') => h(tag, { class: tag === 'span' ? `mark ${r}` : '', 'aria-hidden': 'true' }, MARK[r])
const calm = matchMedia('(prefers-reduced-motion: reduce)')

// ---------- state ----------
let dish = dishes[0]
let guesses: Guess[] = []
let picked: string | null = null
let pickedDish: string | null = null

const key = () => `dishtective:1:${dish.id}`
function load(): Guess[] {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(key()) ?? '[]')
    if (!Array.isArray(saved)) return []
    // Replay the guesses, so an edited dish or a tampered save can't show a wrong result.
    return saved.reduce<Guess[]>((g, s) => {
      const known = s?.kind === 'ingredient' ? ingredients.some((i) => i.id === s.value) : s?.kind === 'dish' && dishNames.includes(s.value)
      return known ? play(dish, g, s.kind, s.value) : g
    }, [])
  } catch { return [] }
}
function save() {
  try { localStorage.setItem(key(), JSON.stringify(guesses.map(({ kind, value }) => ({ kind, value })))) } catch { /* private mode: play on without saving */ }
}

// ---------- pantry ----------
const tiles = new Map(ingredients.map((i) => [i.id, h('button', { type: 'button', 'aria-pressed': 'false', click: () => (picked === i.id ? guessIngredient() : pick(i.id)) }, picture(i.id), i.name)]))
const cells = new Map(ingredients.map((i) => [i.id, h('li', {}, tiles.get(i.id))]))
$('shelf').append(...cells.values())

const resultOf = (id: string) => guesses.find((g) => g.kind === 'ingredient' && g.value === id)?.result

function pick(id: string | null) {
  picked = id
  drawPick()
}
function drawPick() {
  for (const [id, el] of tiles) {
    el.setAttribute('aria-pressed', String(id === picked))
    el.title = id === picked ? 'Click again to guess it' : ''
  }
  const b = $<HTMLButtonElement>('guess')
  b.disabled = !picked
  b.textContent = picked ? `Guess ${ingredient(picked).name.toLowerCase()}` : 'Pick an ingredient'
}
function filter() {
  const found = search($<HTMLInputElement>('find').value)
  const shown = new Set(found.map((i) => i.id))
  $('shelf').append(...found.map((i) => cells.get(i.id)!))
  for (const [id, el] of cells) el.hidden = !shown.has(id)
  $('none').hidden = found.length > 0
  return found
}

/** What just happened, and the clues it opened: the tray can be out of view, and this bar never is. */
function say(r: Result | null, text: string, opened: Clue[] = []) {
  const lead = opened.length > 1 ? `${opened.length}\u00a0new\u00a0clues:` : opened.length ? (cluesOpen(guesses) === MAX_TRIES ? 'Last\u00a0clue:' : 'New\u00a0clue:') : ''
  $('say').replaceChildren(
    h('p', {}, r ? mark(r) : undefined, `${text} ${lead}`.trim()),
    ...opened.map((c) => h('p', { class: `fresh${hasArt(c) ? ' art' : ''}` }, clueArt(c), h('span', {}, h('b', {}, c.label), ` ${c.text}`))),
  )
}

/** Makes a guess, and returns the clues it opened. */
function guess(kind: Guess['kind'], value: string): Clue[] {
  const before = cluesOpen(guesses)
  guesses = play(dish, guesses, kind, value)
  return status(guesses) === 'playing' ? clues(dish).slice(before, cluesOpen(guesses)) : []
}

function guessIngredient() {
  if (!picked || resultOf(picked)) return
  const id = picked
  const opened = guess('ingredient', id)
  const r = checkIngredient(dish, id)
  const { name } = ingredient(id)
  const are = /[^su]s$/.test(name) // olives are, asparagus is
  const all = r === 'green' && guesses.filter((g) => g.result === 'green').length === dish.ingredients.length
  say(r, { green: `${name} ${are ? 'are' : 'is'} in the dish.${all ? ' That’s all 6, so name the dish.' : ''}`, yellow: `${name} ${are ? 'aren’t' : 'isn’t'} in it, but a close relative is.`, grey: `${name} ${are ? 'aren’t' : 'isn’t'} in it, and nor is anything close.` }[r], opened)
  picked = null
  $<HTMLInputElement>('find').value = ''
  filter()
  if (r === 'grey') {
    const t = tiles.get(id)!
    t.classList.add('nope')
    t.addEventListener('animationend', () => t.classList.remove('nope'), { once: true })
  }
  after(r === 'green' ? id : undefined)
}

function after(fresh?: string) {
  save()
  draw(fresh)
  if (status(guesses) !== 'playing') {
    const reveal = $('reveal')
    reveal.focus({ preventScroll: true })
    reveal.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' })
  }
}

$('bar').addEventListener('submit', (e) => {
  e.preventDefault()
  guessIngredient()
})
$('find').addEventListener('input', () => {
  filter()
  const one = onlyIngredient($<HTMLInputElement>('find').value)
  pick(one && !resultOf(one.id) ? one.id : null)
})
$('find').addEventListener('keydown', (e) => {
  // With several matches, the first Enter picks the top one and the second guesses it.
  const q = $<HTMLInputElement>('find').value
  if (e.key !== 'Enter' || picked || !q.trim()) return
  e.preventDefault()
  pick(search(q).find((i) => !resultOf(i.id))?.id ?? null)
})
document.addEventListener('keydown', (e) => {
  if (e.key.length !== 1 || e.key === ' ' || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]') || status(guesses) !== 'playing') return
  if (e.target instanceof HTMLInputElement) return
  $('find').focus()
})

// ---------- naming the dish ----------
const box = $<HTMLDialogElement>('dishbox')
const dishFind = $<HTMLInputElement>('dishfind')
const triedDishes = () => new Set(guesses.filter((g) => g.kind === 'dish').map((g) => g.value))
function drawDishes() {
  const tried = triedDishes()
  const found = searchDishes(dishFind.value)
  $('dishlist').replaceChildren(
    ...found.map((n) => h('li', {
      role: 'option', 'aria-selected': String(n === pickedDish), 'aria-disabled': tried.has(n) ? 'true' : undefined,
      click: () => { if (!tried.has(n)) { pickedDish = n; drawDishes() } },
    }, n)),
    found.length ? '' : h('li', { class: 'empty' }, 'No dish by that name on the list.'),
  )
  const serve = $<HTMLButtonElement>('serve')
  serve.disabled = !pickedDish
  serve.textContent = pickedDish ? `Guess ${pickedDish}` : 'Pick a dish'
}
$('name').addEventListener('click', () => {
  dishFind.value = ''
  pickedDish = null
  const left = MAX_TRIES - triesUsed(guesses)
  $('dishcost').textContent = left <= WRONG_DISH_COST ? 'If you’re wrong, this round is over.' : `If you’re wrong, it costs ${WRONG_DISH_COST} of your ${left} tries, but opens ${WRONG_DISH_COST} clues.`
  drawDishes()
  box.showModal()
  $('dishlist').scrollTop = 0
})
dishFind.addEventListener('input', () => {
  const one = onlyDish(dishFind.value)
  pickedDish = one && !triedDishes().has(one) ? one : null
  drawDishes()
  $('dishlist').scrollTop = 0
})
dishFind.addEventListener('keydown', (e) => {
  const down = e.key === 'ArrowDown' || (e.key === 'Enter' && !pickedDish && dishFind.value.trim() !== '')
  if (!down && e.key !== 'ArrowUp') return
  e.preventDefault()
  const open = [...$('dishlist').querySelectorAll<HTMLElement>('[role=option]:not([aria-disabled])')]
  const i = open.findIndex((o) => o.textContent === pickedDish)
  const to = open[Math.max(0, Math.min(open.length - 1, i + (down ? 1 : -1)))]
  if (!to) return
  pickedDish = to.textContent
  drawDishes()
  $('dishlist').querySelector('[aria-selected=true]')?.scrollIntoView({ block: 'nearest' })
})
$('dishform').addEventListener('submit', (e) => {
  e.preventDefault()
  if (!pickedDish) return
  const name = pickedDish
  const opened = guess('dish', name)
  box.close()
  if (status(guesses) !== 'won') say('wrong-dish', `It isn’t ${name}. That cost ${WRONG_DISH_COST} tries.`, opened)
  after()
})

// ---------- rules ----------
const rules = $<HTMLDialogElement>('rules')
// The example is a dish the demo doesn't have, so the rules never give anything away.
$('keys').append(...([
  ['apple', 'green', 'Apple is one of the 6, so it lands on a plate.'],
  ['cream', 'yellow', 'Cream isn’t in it, but a close relative is: butter.'],
  ['shrimp', 'grey', 'Shrimp isn’t in it, and nor is anything close.'],
] as const).map(([id, r, text]) => h('li', {}, h('span', { class: r }, picture(id), mark(r)), text)))
$('how').addEventListener('click', () => {
  rules.showModal()
  rules.scrollTop = 0 // focus goes to the button at the end, which would scroll past the rules on a small phone
})
for (const b of document.querySelectorAll('[data-close]')) b.addEventListener('click', () => b.closest('dialog')!.close())
for (const d of [box, rules]) d.addEventListener('click', (e) => { if (e.target === d) d.close() })

// ---------- drawing ----------
const slots = Array.from({ length: 6 }, () => h('li'))
$('slots').append(...slots)
document.documentElement.style.setProperty('--plate', `url("${art('plate.webp')}")`)
const clueRows = Array.from({ length: MAX_TRIES }, () => h('div'))
$('clues').append(...clueRows)
const IN_WORDS = new Set(['Flavor', 'Texture', 'Served', 'Region'])
const hasArt = (c: Clue): boolean => !!c.style || c.label === 'Blurred picture'
/** The picture a clue comes with, if it has one. The dish is a background, so a long press can't show it sharp. */
function clueArt(c: Clue, sharp = false) {
  if (!hasArt(c)) return undefined
  if (c.style) return loop(`style-${c.style}`, '', 480, 300)
  return h('div', { class: sharp ? 'photo' : 'photo blurred' }, h('div', { style: `background-image:url("${art(`${dish.slug}-5.webp`)}")` }))
}
const CLOCHE = '<svg class="cloche" viewBox="0 0 48 32" aria-hidden="true"><path fill="var(--c)" d="M22 5a3 3 0 1 1 4 0c9 1 16 8 17 17H5C6 13 13 6 22 5zM2 24h44v3a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z"/></svg>'

function draw(fresh?: string) {
  const state = status(guesses)
  const over = state !== 'playing'
  const used = triesUsed(guesses)

  const found = guesses.filter((g) => g.result === 'green').map((g) => g.value)
  const plates = over ? [...found, ...dish.ingredients.filter((i) => !found.includes(i))] : found
  slots.forEach((li, i) => {
    const id = plates[i]
    if (li.dataset.id === (id ?? '') && li.childElementCount) return
    li.dataset.id = id ?? ''
    li.className = id ? `on${found.includes(id) ? '' : ' missed'}${id === fresh ? ' new' : ''}` : ''
    li.replaceChildren(h('div', { class: 'plate' }, id ? picture(id) : undefined), h('b', {}, id ? ingredient(id).name : h('span', { class: 'sr' }, 'Not found yet')))
  })

  $('pips').replaceChildren(
    ...guesses.map((g) => {
      const isDish = g.kind === 'dish'
      const label = isDish ? g.value : ingredient(g.value).name
      const words = { green: 'in the dish', yellow: 'close', grey: 'not in the dish', win: 'correct dish', 'wrong-dish': 'wrong dish' }[g.result]
      const li = h('li', { class: `${g.result}${g.result === 'wrong-dish' ? ' two' : ''}`, title: `${label}: ${words}` }, isDish ? undefined : picture(g.value), mark(g.result, 'i'), h('span', { class: 'sr' }, `${label}: ${words}`))
      if (isDish) li.insertAdjacentHTML('afterbegin', CLOCHE)
      return li
    }),
    ...Array.from({ length: MAX_TRIES - used }, () => h('li', { 'aria-hidden': 'true' })),
  )
  const left = MAX_TRIES - used
  $('left').textContent = over ? (state === 'won' ? `Solved in ${used} of ${MAX_TRIES} tries` : 'Out of tries') : `${left} ${left === 1 ? 'try' : 'tries'} left`

  $('tray').className = over ? 'over' : ''
  const open = cluesOpen(guesses)
  clues(dish).forEach((c, i) => {
    const wait = Math.max(0, i + 1 - open)
    const el = clueRows[i]
    const now = `${wait} ${over}`
    if (el.dataset.now === now) return // a loop that is playing keeps playing
    const isNew = !wait && !over && !!el.dataset.now
    el.dataset.now = now
    el.className = `${IN_WORDS.has(c.label) ? 'words' : 'tile'}${hasArt(c) ? ' art' : ''} ${wait === 1 ? 'next' : wait ? 'shut' : isNew ? 'open new' : 'open'}`
    el.replaceChildren(
      h('dt', {}, c.label),
      wait === 1 ? h('dd', {}, 'Opens next')
        : wait ? h('dd', {}, h('span', { class: 'opens' }, 'Opens in '), `${wait} tries`)
        : h('dd', {}, clueArt(c, over), hasArt(c) ? h('span', {}, c.style ? c.text : over ? dish.name : 'The dish') : c.text),
    )
  })

  for (const [id, el] of tiles) {
    const r = resultOf(id)
    el.disabled = !!r
    el.className = `${r ?? ''}${el.classList.contains('nope') ? ' nope' : ''}`
    el.querySelector('.mark')?.remove()
    if (r) el.append(mark(r))
    const words = r && { green: 'in the dish', yellow: 'close', grey: 'not in the dish', win: '', 'wrong-dish': '' }[r]
    if (words) el.setAttribute('aria-label', `${ingredient(id).name}, ${words}`)
    else el.removeAttribute('aria-label')
  }
  drawPick()

  $('pantry').hidden = over
  $('reveal').hidden = !over
  $('reveal').replaceChildren(...(over ? answer(state === 'won') : []))
}

// ---------- the answer, and how it's cooked ----------
const watch = new IntersectionObserver((es) => {
  for (const { target, isIntersecting } of es) {
    const v = target as HTMLVideoElement
    if (isIntersecting) void v.play().catch(() => { /* the poster stays */ })
    else v.pause()
  }
}, { rootMargin: '80px' })

/** The single-file build stores videos inside the page as text. Safari is unreliable with those, so turn them back into files. */
const videos = new Map<string, string>()
function video(name: string): string {
  const src = art(name)
  if (!src.startsWith('data:')) return src
  if (!videos.has(name)) {
    const bytes = Uint8Array.from(atob(src.slice(src.indexOf(',') + 1)), (c) => c.charCodeAt(0))
    videos.set(name, URL.createObjectURL(new Blob([bytes], { type: 'video/mp4' })))
  }
  return videos.get(name)!
}

/** A cooking action that repeats, or its still for people who prefer less motion. Without alt text, it's decoration. */
function loop(name: string, alt: string, width: number, height: number) {
  const still = art(`${name}.webp`)
  const src = video(`${name}.mp4`)
  if (calm.matches || !src) return h('img', { src: still, alt, width, height })
  const v = h('video', { src, poster: still, ...(alt ? { 'aria-label': alt, role: 'img' } : { 'aria-hidden': 'true' }), width, height, loop: true, playsinline: true, preload: 'auto' })
  v.muted = true
  watch.observe(v)
  return v
}

function answer(won: boolean): Node[] {
  const text = shareText(dish, guesses)
  const used = triesUsed(guesses)
  const missed = dish.ingredients.length - guesses.filter((g) => g.result === 'green').length
  const next = dishes[(dishes.indexOf(dish) + 1) % dishes.length]
  const copy = h('button', {
    id: 'copy', type: 'button',
    click: async () => {
      if (navigator.share && matchMedia('(pointer: coarse)').matches) {
        try { await navigator.share({ text }); return } catch (e) { if ((e as Error).name === 'AbortError') return }
      }
      try {
        await navigator.clipboard.writeText(text)
        copy.textContent = 'Copied'
      } catch {
        getSelection()?.selectAllChildren(line)
        copy.textContent = 'Press Ctrl or ⌘ + C to copy'
      }
      setTimeout(() => { copy.textContent = 'Copy result' }, 2500)
    },
  }, 'Copy result')
  const line = h('pre', {}, text)
  return [
    h('div', { class: 'answer' },
      h('img', { src: art(`${dish.slug}-5.webp`), alt: `${dish.name}, ready to eat`, width: 960, height: 720 }),
      h('div', {},
        h('h2', {}, dish.name),
        h('p', {}, won
          ? `You named it in ${used} ${used === 1 ? 'try' : 'tries'}${missed ? `, with ${missed} ${missed === 1 ? 'ingredient' : 'ingredients'} still hidden` : ' and found every ingredient'}.`
          : `That’s all 10 tries. You found ${6 - missed} of the 6 ingredients.`),
        line,
        h('div', { class: 'row' }, copy, h('a', { id: 'next', href: `#dish-${next.id}` }, `Play dish ${next.id}`),
          h('button', { id: 'again', type: 'button', click: () => { guesses = []; save(); start() } }, 'Play this one again')))),
    h('h2', {}, 'How it’s made'),
    h('ol', { class: 'steps' }, ...dish.steps.map((s, i) => h('li', {}, loop(`${dish.slug}-${i + 1}`, `${s.title}. ${s.text}`, 640, 480), h('h3', {}, s.title), h('p', {}, s.text)))),
  ]
}

// ---------- start ----------
function start() {
  const id = Number(location.hash.replace('#dish-', ''))
  dish = dishes.find((d) => d.id === id) ?? dishes[0]
  guesses = load()
  picked = null
  $<HTMLInputElement>('find').value = ''
  filter()
  say(null, 'Guess an ingredient, or name the dish. Every try opens a new clue.')
  $('dishes').replaceChildren(h('span', { 'aria-hidden': 'true' }, 'Dish'), ...dishes.map((d) => h('a', { href: `#dish-${d.id}`, 'aria-label': `Dish ${d.id}`, 'aria-current': d === dish ? 'page' : undefined }, `${d.id}`)))
  for (const li of slots) li.replaceChildren()
  for (const el of clueRows) delete el.dataset.now
  watch.disconnect()
  draw()
  scrollTo({ top: 0 })
}
addEventListener('hashchange', start)
start()
