// Presentation only. Required image CRUD belongs to the application's business model.
import slots from './media-slots.json'
export type EntityIdentity = string | number
export type EntityMedia = Readonly<{
  localPath: string
  purpose: 'representative' | 'context'
  provenance: string
}>
export type EntityMediaMap = Readonly<Record<string, EntityMedia>>

export function entityMediaKey(type: string, identity: EntityIdentity): string {
  return JSON.stringify([type, String(identity)])
}

export function localImagePath(value: unknown): string | undefined {
  if (typeof value !== 'string' || !value.startsWith('/') || value.startsWith('//')) return
  try {
    const decoded = decodeURIComponent(value)
    if (/[\\?#\u0000-\u001f\u007f]/.test(decoded) || decoded.startsWith('//') ||
        decoded.split('/').slice(1).some(part => !part || part === '.' || part === '..') ||
        !/\.(png|jpe?g|webp)$/i.test(decoded)) return
    return value
  } catch {
    return
  }
}

export function getEntityMedia(map: EntityMediaMap, type: string,
                               identity: EntityIdentity | null | undefined): EntityMedia | undefined {
  if (!type.trim() || identity == null || !String(identity).trim() ||
      (typeof identity === 'number' && !Number.isFinite(identity))) return
  const media = map[entityMediaKey(type, identity)]
  const localPath = localImagePath(media?.localPath)
  if (!media || !localPath || !['representative', 'context'].includes(media.purpose) || !media.provenance?.trim()) return
  return { localPath, purpose: media.purpose, provenance: media.provenance }
}

// Populate only with existing IDs/codes and localized real assets; never alter seed data.
export const entityMedia: EntityMediaMap = Object.freeze(slots.entities as EntityMediaMap)
