import { readdirSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { checkIngredient, dishes, dishNames, fold, ingredient, ingredients, isDish, onlyDish, onlyIngredient, play, regionOpen, search, searchDishes, shareText, status, triesUsed, type Guess } from './game'

const [shakshuka] = dishes
const run = (...g: [Guess['kind'], string][]) => g.reduce<Guess[]>((s, [k, v]) => play(shakshuka, s, k, v), [])

describe('the sample round in the plan', () => {
  const g = run(['ingredient', 'tomato'], ['ingredient', 'chili-pepper'], ['ingredient', 'red-bell-pepper'], ['ingredient', 'cheddar'],
    ['ingredient', 'onion'], ['ingredient', 'egg'], ['dish', 'Shakshuka'])
  it('gives the same colors', () => expect(g.map((x) => x.result)).toEqual(['green', 'yellow', 'green', 'grey', 'green', 'green', 'win']))
  it('gives the same share line', () => expect(shareText(shakshuka, g)).toBe('Dishtective #1  7/10\n🟩🟨🟩⬜🟩🟩🍽️'))
  it('opens the region after try 5', () => {
    expect(regionOpen(g.slice(0, 4))).toBe(false)
    expect(regionOpen(g.slice(0, 5))).toBe(true)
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
  })
  it('puts names that start with the text first', () => {
    expect(searchDishes('pi').slice(0, 2)).toEqual(['Pico de gallo', 'Pierogi'])
  })
})

describe('content', () => {
  it('has 6 known ingredients per dish, and 4 steps', () => {
    for (const d of dishes) {
      expect(new Set(d.ingredients).size).toBe(6)
      expect(d.steps).toHaveLength(4)
      for (const i of d.ingredients) expect(checkIngredient(d, i)).toBe('green')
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
    expect(new Set(dishNames.map(fold)).size).toBe(dishNames.length)
    expect(new Set(ingredients.map((i) => i.id)).size).toBe(ingredients.length)
  })
  it('has a picture for everything', () => {
    const art = new Set(readdirSync(new URL('./art', import.meta.url)))
    for (const i of ingredients) expect(art, i.id).toContain(`${i.id}.webp`)
    for (const d of dishes) {
      expect(art).toContain(`${d.slug}-5.webp`)
      for (const n of [1, 2, 3, 4]) for (const ext of ['mp4', 'webp']) expect(art).toContain(`${d.slug}-${n}.${ext}`)
    }
  })
})
