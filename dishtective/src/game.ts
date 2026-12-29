import dishData from './data/dishes.json'
import ingredientData from './data/ingredients.json'
import otherDishes from './data/dish-names.json'
import styleNames from './data/styles.json'

export type Dish = (typeof dishData)[number]
export type Ingredient = (typeof ingredientData)[number]
export type Result = 'green' | 'yellow' | 'grey' | 'win' | 'wrong-dish'
export interface Guess { kind: 'ingredient' | 'dish'; value: string; result: Result }
export interface Clue { label: string; text: string; style?: string }

export const dishes: Dish[] = dishData
/** The fixed set of cooking styles. Each has one picture, drawn without food, that every dish shares. */
export const styles: Record<string, string> = styleNames
/** Alphabetical, so the order of the pantry never hints at a dish. */
export const ingredients: Ingredient[] = [...ingredientData].sort((a, b) => a.name.localeCompare(b.name, 'en'))
export const MAX_TRIES = 10
export const WRONG_DISH_COST = 2

const byId = new Map(ingredients.map((i) => [i.id, i]))
export const ingredient = (id: string): Ingredient => {
  const i = byId.get(id)
  if (!i) throw new Error(`Unknown ingredient: ${id}`)
  return i
}

/** Every name a player can pick, including dishes the game never uses. */
export const dishNames: string[] = [...dishes.map((d) => d.name), ...otherDishes].sort((a, b) => a.localeCompare(b, 'en'))

export const fold = (s: string): string =>
  s.normalize('NFD').replace(/\p{M}/gu, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim().toLowerCase()

export function checkIngredient(dish: Dish, id: string): 'green' | 'yellow' | 'grey' {
  if (dish.ingredients.includes(id)) return 'green'
  const { family } = ingredient(id)
  return dish.ingredients.some((i) => ingredient(i).family === family) ? 'yellow' : 'grey'
}

export const isDish = (dish: Dish, name: string): boolean => [dish.name, ...dish.aliases].some((n) => fold(n) === fold(name))

export const triesUsed = (guesses: Guess[]): number =>
  Math.min(MAX_TRIES, guesses.reduce((n, g) => n + (g.result === 'wrong-dish' ? WRONG_DISH_COST : 1), 0))

export function status(guesses: Guess[]): 'playing' | 'won' | 'lost' {
  if (guesses.some((g) => g.result === 'win')) return 'won'
  return triesUsed(guesses) >= MAX_TRIES ? 'lost' : 'playing'
}

/** Adds a guess. A repeat, or a guess after the end, changes nothing and costs nothing. */
export function play(dish: Dish, guesses: Guess[], kind: Guess['kind'], value: string): Guess[] {
  if (status(guesses) !== 'playing' || guesses.some((g) => g.kind === kind && g.value === value)) return guesses
  const result: Result = kind === 'ingredient' ? checkIngredient(dish, value) : isDish(dish, value) ? 'win' : 'wrong-dish'
  return [...guesses, { kind, value, result }]
}

/** A dish's clues, in the order they open. */
export function clues(dish: Dish): Clue[] {
  const style = (n: number): Clue => ({ label: 'Cooking style', text: styles[dish.styles[n]], style: dish.styles[n] })
  return [
    { label: 'Flavor', text: dish.hints.flavor },
    { label: 'Texture', text: dish.hints.texture },
    { label: 'Served', text: dish.hints.served },
    style(0),
    style(1),
    { label: 'Region', text: dish.region },
    style(2),
    style(3),
    { label: 'Blurred picture', text: 'The dish, out of focus' },
    { label: 'First letter', text: fold(dish.name)[0].toUpperCase() },
  ]
}

/** One clue is open at the start, every try used opens the next one, and the end of the round opens them all. */
export const cluesOpen = (guesses: Guess[]): number => (status(guesses) === 'playing' ? 1 + triesUsed(guesses) : MAX_TRIES)

/** Best matches first: names that start with the text, then words that do, then anything containing it. */
function match<T>(all: T[], names: (x: T) => string[], query: string): T[] {
  const q = fold(query)
  if (!q) return all
  const rank = (x: T) => {
    const n = names(x).map(fold)
    if (n.includes(q)) return 0
    if (n.some((a) => a.startsWith(q))) return 1
    if (n.some((a) => a.split(' ').some((w) => w.startsWith(q)))) return 2
    return n.some((a) => a.includes(q)) ? 3 : 4
  }
  return all.map((x) => ({ x, r: rank(x) })).filter((m) => m.r < 4).sort((a, b) => a.r - b.r).map((m) => m.x)
}

const ingredientNames = (i: Ingredient) => [i.name, ...i.also]
const allNames = new Map(dishes.map((d) => [d.name, [d.name, ...d.aliases]]))
const namesOf = (dishName: string) => allNames.get(dishName) ?? [dishName]

export const search = (query: string): Ingredient[] => match(ingredients, ingredientNames, query)
export const searchDishes = (query: string): string[] => match(dishNames, namesOf, query)

/** The one thing the text can mean, if there is one. Guesses cost tries, so a half-typed name never counts. */
function only<T>(found: T[], names: (x: T) => string[], query: string): T | undefined {
  const q = fold(query)
  if (!q) return undefined
  const exact = found.filter((x) => names(x).map(fold).includes(q))
  return exact.length === 1 ? exact[0] : found.length === 1 ? found[0] : undefined
}
export const onlyIngredient = (query: string): Ingredient | undefined => only(search(query), ingredientNames, query)
export const onlyDish = (query: string): string | undefined => only(searchDishes(query), namesOf, query)

const SQUARE: Record<Result, string> = { green: '🟩', yellow: '🟨', grey: '⬜', win: '🍽️', 'wrong-dish': '🟥' }
export const shareText = (dish: Dish, guesses: Guess[]): string =>
  `Dishtective #${dish.id}  ${status(guesses) === 'won' ? triesUsed(guesses) : 'X'}/${MAX_TRIES}\n${guesses.map((g) => SQUARE[g.result]).join('')}`
