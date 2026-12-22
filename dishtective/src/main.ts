import './style.css'
import {
  checkIngredient, dishes, dishNames, ingredient, ingredients, MAX_TRIES, onlyDish, onlyIngredient, play, regionOpen, REGION_AFTER, search, searchDishes, shareText, status, triesUsed, WRONG_DISH_COST,
  type Guess, type Result,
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

function say(r: Result | null, text = '') {
  $('say').replaceChildren(...(r ? [mark(r), text] : [text]))
}

function guessIngredient() {
  if (!picked || resultOf(picked)) return
  const id = picked
  const next = play(dish, guesses, 'ingredient', id)
  if (next === guesses) return
  const regionWas = regionOpen(guesses)
  guesses = next
  const r = checkIngredient(dish, id)
  const { name } = ingredient(id)
  const all = r === 'green' && guesses.filter((g) => g.result === 'green').length === dish.ingredients.length
  const extra = all ? ' That’s all 6, so name the dish.' : !regionWas && regionOpen(guesses) && status(guesses) === 'playing' ? ' The region clue is open.' : ''
  say(r, { green: `${name} is in the dish.`, yellow: `${name} isn’t in it, but a close relative is.`, grey: `${name} isn’t in it, and nor is anything close.` }[r] + extra)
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
  $('dishcost').textContent = left <= WRONG_DISH_COST ? 'If you’re wrong, this round is over.' : `If you’re wrong, it costs ${WRONG_DISH_COST} of your ${left} tries.`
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
  guesses = play(dish, guesses, 'dish', name)
  box.close()
  if (status(guesses) !== 'won') say('wrong-dish', `It isn’t ${name}. That cost ${WRONG_DISH_COST} tries.`)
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

  $('flavor').textContent = dish.hints.flavor
  $('texture').textContent = dish.hints.texture
  $('served').textContent = dish.hints.served
  const open = regionOpen(guesses)
  $('region-row').className = open ? 'open' : 'shut'
  $('region').textContent = open ? dish.region : `Opens in ${REGION_AFTER - used} more ${REGION_AFTER - used === 1 ? 'try' : 'tries'}`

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

function action(n: number, alt: string) {
  const still = art(`${dish.slug}-${n}.webp`)
  const src = video(`${dish.slug}-${n}.mp4`)
  if (calm.matches || !src) return h('img', { src: still, alt, width: 640, height: 480 })
  const v = h('video', { src, poster: still, 'aria-label': alt, role: 'img', width: 640, height: 480, loop: true, playsinline: true, preload: 'auto' })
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
    h('ol', { class: 'steps' }, ...dish.steps.map((s, i) => h('li', {}, action(i + 1, `${s.title}. ${s.text}`), h('h3', {}, s.title), h('p', {}, s.text)))),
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
  say(null, 'Guess the 6 main ingredients, then name the dish.')
  $('dishes').replaceChildren(...dishes.map((d) => h('a', { href: `#dish-${d.id}`, 'aria-current': d === dish ? 'page' : undefined }, `Dish ${d.id}`)))
  for (const li of slots) li.replaceChildren()
  watch.disconnect()
  draw()
  scrollTo({ top: 0 })
}
addEventListener('hashchange', start)
start()
