import { http } from '../api/http'
import { pageContent } from './presentation'

export type MediaAsset = {
  id: number
  publicUrl: string
  originalName: string
  mimeType: string
  altText?: string
  caption?: string
  sortOrder: number
  ownerType?: string
  ownerId?: number
  slotName?: string
  cover?: boolean
}

export async function listOwnedMedia(ownerType: string, ownerId: number, slotName?: string) {
  const res = await http.get<any, { data: MediaAsset[] }>('/api/media/owned', { params: { ownerType, ownerId, ...(slotName ? { slotName } : {}) } })
  return res.data || []
}

export async function listPublicMedia(ownerType: string, ownerId: number, slotName?: string) {
  const res = await http.get<any, { data: MediaAsset[] }>('/api/public/media', { params: { ownerType, ownerId, ...(slotName ? { slotName } : {}) } })
  return res.data || []
}

export async function listLibraryMedia(params: Record<string, any> = {}) {
  const res = await http.get<any, any>('/api/media', { params })
  return pageContent(res.data) as MediaAsset[]
}

export async function uploadMedia(file: File, ownerType: string, ownerId: number, slotName: string, meta: Record<string, string> = {}) {
  const form = new FormData()
  form.append('file', file)
  form.append('ownerType', ownerType)
  form.append('ownerId', String(ownerId))
  form.append('slotName', slotName)
  Object.entries(meta).forEach(([key, value]) => { if (value) form.append(key, value) })
  const res = await http.post<any, { data: MediaAsset }>('/api/media', form)
  return res.data
}

export function firstImage(items: MediaAsset[]) {
  return [...items].sort((a, b) => Number(Boolean(b.cover)) - Number(Boolean(a.cover)) || a.sortOrder - b.sortOrder)
    .find((item) => item.publicUrl && item.mimeType?.startsWith('image/'))
}
