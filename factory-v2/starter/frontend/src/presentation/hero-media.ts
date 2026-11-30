import { entityMediaKey, getEntityMedia, type EntityMedia, type EntityMediaMap } from './entity-media'

// Optional in older frontends receiving a Golden Hero from Product Finisher.
const files = import.meta.glob('./media-slots.json', { eager: true, import: 'default' })
const heroes = (files['./media-slots.json'] as { heroes?: EntityMediaMap } | undefined)?.heroes || {}
export function getHeroMedia(slot: string | undefined): EntityMedia | undefined {
  if (!slot) return
  return getEntityMedia({ [entityMediaKey('hero', slot)]: heroes[slot] }, 'hero', slot)
}
