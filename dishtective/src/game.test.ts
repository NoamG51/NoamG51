import { readdirSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { checkIngredient, clues, cluesOpen, dishes, dishNames, fold, ingredient, ingredients, isDish, MAX_TRIES, onlyDish, onlyIngredient, play, search, searchDishes, shareText, status, styles, triesUsed, type Guess } from './game'

const [shakshuka] = dishes
const run = (...g: [Guess['kind'], string][]) => g.reduce<Guess[]>((s, [k, v]) => play(shakshuka, s, k, v), [])

describe('the sample round in the plan', () => {
  const g = run(['ingredient', 'tomato'], ['ingredient', 'chili-pepper'], ['ingredient', 'cheddar'], ['ingredient', 'egg'], ['dish', 'Shakshuka'])
  it('gives the same colors', () => expect(g.map((x) => x.result)).toEqual(['green', 'yellow', 'grey', 'green', 'win']))
  it('gives the same share line', () => expect(shareText(shakshuka, g)).toBe('Dishtective #1  5/10\n🟩🟨⬜🟩🍽️'))
  it('opens the same clue after each try', () => {
    const newest = [0, 1, 2, 3, 4].map((n) => clues(shakshuka)[cluesOpen(g.slice(0, n)) - 1])
    expect(newest.map((c) => `${c.label}: ${c.text}`)).toEqual([
      'Flavor: Tangy and gently spicy, with a smoky edge',
      'Texture: Soft and saucy, with runny centers',
      'Served: Hot, straight from the pan, with bread for dipping',
      'Cooking style: Chop',
      'Cooking style: Sauté',
    ])
  })
})

describe('clues', () => {
  it('come in the order the plan gives, one for every try', () => {
    expect(clues(shakshuka).map((c) => c.label)).toEqual(['Flavor', 'Texture', 'Served', 'Cooking style', 'Cooking style', 'Region', 'Cooking style', 'Cooking style', 'Blurred picture', 'First letter'])
    expect(clues(shakshuka)).toHaveLength(MAX_TRIES)
  })
  it('start with one open', () => expect(cluesOpen([])).toBe(1))
  it('open two at a time after a wrong dish', () => expect(cluesOpen(run(['dish', 'Paella']))).toBe(3))
  it('stay as they are after a repeated guess', () => expect(cluesOpen(run(['ingredient', 'egg'], ['ingredient', 'egg']))).toBe(2))
  it('are all open once the round is over', () => expect(cluesOpen(run(['dish', 'Shakshuka']))).toBe(10))
  it('say which cooking style they show, so it can be drawn', () => {
    expect(clues(shakshuka).map((c) => c.style)).toEqual([undefined, undefined, undefined, 'chop', 'saute', undefined, 'simmer', 'poach', undefined, undefined])
  })
  it('end with a plain capital letter', () => {
    expect(clues(shakshuka)[9].text).toBe('S')
    expect(clues({ ...shakshuka, name: 'Éclair' })[9].text).toBe('E')
  })
})

describe('tries', () => {
  it('charges 2 for a wrong dish', () => expect(triesUsed(run(['dish', 'Paella']))).toBe(2))
  it('never charges for a repeat', () => expect(run(['ingredient', 'egg'], ['ingredient', 'egg'])).toHaveLength(1))
  it('ends at 10, even when the last guess would cost 11', () => {
    const nine = run(...['apple', 'rice', 'corn', 'bread', 'salmon', 'shrimp', 'bacon', 'lemon', 'lime'].map((v) => ['ingredient', v] as [Guess['kind'], string]))
    expect(status(nine)).toBe('playing')
    const end = play(shakshuka, nine, 'dish', 'Paella')
    expect([triesUsed(end), status(end), shareText(shakshuka, end).includes('X/10')]).toEqual([10, 'lost', true])
    expect(play(shakshuka, end, 'dish', 'Shakshuka')).toBe(end)
    expect(status(play(shakshuka, nine, 'dish', 'Shakshuka'))).toBe('won')
  })
})

describe('names', () => {
  it('accepts aliases and accents', () => {
    expect(isDish(shakshuka, 'Shakshouka')).toBe(true)
    expect(fold('Crème brûlée')).toBe('crème brûlée'.normalize('NFD').replace(/\p{M}/gu, ''))
  })
  it('finds other names for an ingredient', () => {
    expect(search('aubergine')[0].id).toBe('eggplant')
    expect(search('jalapeno')[0].id).toBe('chili-pepper')
    expect(search('zzz')).toEqual([])
  })
  it('only settles on a name when the text can mean one thing', () => {
    expect(onlyIngredient('pepper')).toBeUndefined()
    expect(onlyIngredient('capsicum')).toBeUndefined()
    expect(onlyIngredient('egg')?.id).toBe('egg')
    expect(onlyIngredient('avo')?.id).toBe('avocado')
    expect(onlyIngredient('')).toBeUndefined()
    expect(onlyDish('pi')).toBeUndefined()
    expect(onlyDish('eggs in purgatory')).toBe('Shakshuka')
    expect(onlyDish('bolognese')).toBe('Spaghetti bolognese')
    for (const n of ["shepherd's pie", 'shepherds pie', 'cottage pie']) expect(onlyDish(n)).toBe('Shepherd’s pie')
  })
  it('puts names that start with the text first', () => {
    expect(searchDishes('pi').slice(0, 2)).toEqual(['Pico de gallo', 'Pierogi'])
  })
})

describe('content', () => {
  it('numbers the dishes from 1, each with its own name for files', () => {
    expect(dishes.map((d) => d.id)).toEqual(dishes.map((_, i) => i + 1))
    expect(new Set(dishes.map((d) => d.slug)).size).toBe(dishes.length)
  })
  it('has 6 known ingredients per dish, and 4 steps', () => {
    for (const d of dishes) {
      expect(new Set(d.ingredients).size).toBe(6)
      expect(d.steps).toHaveLength(4)
      for (const i of d.ingredients) expect(checkIngredient(d, i)).toBe('green')
    }
  })
  it('has 4 different cooking styles per dish, each from the fixed set and each in the recipe', () => {
    for (const d of dishes) {
      expect(new Set(d.styles).size).toBe(4)
      const recipe = fold(d.steps.map((s) => `${s.title} ${s.text}`).join(' '))
      for (const s of d.styles) {
        expect(styles, `${d.name}: ${s}`).toHaveProperty(s)
        expect(recipe, `${d.name}: ${s}`).toMatch(new RegExp(`\\b${fold(styles[s])}\\b`))
      }
    }
  })
  it('never names an ingredient or the dish in a hint', () => {
    for (const d of dishes) {
      const text = ` ${fold(Object.values(d.hints).join(' '))} `
      for (const n of [d.name, ...d.aliases, ...d.ingredients.flatMap((i) => [ingredient(i).name, ...ingredient(i).also])]) expect(text).not.toContain(` ${fold(n)} `)
    }
  })
  it('keeps the pantry alphabetical, so its order gives nothing away', () => {
    const names = ingredients.map((i) => i.name)
    expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b, 'en')))
    expect(search('')).toEqual(ingredients)
  })
  it('lists each name once', () => {
    const every = [...dishNames, ...dishes.flatMap((d) => d.aliases)].map(fold)
    expect(new Set(every).size).toBe(every.length)
    expect(new Set(ingredients.map((i) => i.id)).size).toBe(ingredients.length)
  })
  it('has a picture for everything', () => {
    const art = new Set(readdirSync(new URL('./art', import.meta.url)))
    for (const i of ingredients) expect(art, i.id).toContain(`${i.id}.webp`)
    for (const d of dishes) {
      expect(art).toContain(`${d.slug}-5.webp`)
      for (const n of [1, 2, 3, 4]) for (const ext of ['mp4', 'webp']) expect(art).toContain(`${d.slug}-${n}.${ext}`)
    }
    for (const s of Object.keys(styles)) for (const ext of ['mp4', 'webp']) expect(art).toContain(`style-${s}.${ext}`)
  })
})
