import type { Entry, RecordItem, WorkItem } from '@compositions/content'
import type { DashboardChartView } from '@golden-dashboard/DashboardChart.vue'

// Isolated example records, never imported by starter business pages or seeds.
export const media = {
  localPath: '/composition-assets/fieldwork.jpg', purpose: 'representative' as const,
  provenance: 'factory-v2/visual/product-references/assets/provenance.json'
}
export const entries: Entry[] = [
  { id: 'entry-1', name: 'City field collection', category: 'Collections', status: 'Available', description: 'A visual collection of public spaces, with supporting observations.', media, imageAlt: 'Representative real street scene in Stuttgart', availability: 'Updated today' },
  { id: 'entry-2', name: 'Project handbook', category: 'Guides', status: 'Published', description: 'Reference material for planning, collaboration and documenting changes.', availability: 'Edition 3' },
  { id: 'entry-3', name: 'Regional overview', category: 'Collections', status: 'Available', description: 'A compact overview with local context and related working notes.', media, imageAlt: 'Representative real street scene, not a specific project site', availability: 'Updated yesterday' },
  ...Array.from({ length: 9 }, (_, i) => ({ id: `entry-${i + 4}`, name: `Working reference ${i + 4}`, category: 'Guides', status: 'Draft', description: 'Supporting material awaiting editorial review.', availability: 'Draft copy' }))
]
export const work: WorkItem[] = [
  { id: 'work-1', title: 'Collection update', status: 'In progress', owner: 'Alex Morgan', updatedAt: 'Today, 09:30', summary: 'Review the current collection and consolidate the latest observations.', details: [{ label: 'Owner', value: 'Alex Morgan' }, { label: 'Due', value: 'Today, 16:00' }, { label: 'Reference', value: 'COL-024' }], history: [{ title: 'Assigned', date: 'Yesterday, 14:10', description: 'The current collection and notes were shared.' }], actions: [{ id: 'save-note', label: 'Save note', primary: true }, { id: 'close', label: 'Close', disabled: true }] },
  { id: 'work-2', title: 'Handbook review', status: 'Ready', owner: 'Jamie Lee', updatedAt: 'Yesterday, 15:00', summary: 'Review the revised handbook before publication.', details: [{ label: 'Owner', value: 'Jamie Lee' }, { label: 'Reference', value: 'DOC-018' }], history: [], actions: [{ id: 'open-guide', label: 'Open guide', primary: true }] }
]
export const records: RecordItem[] = [
  { id: 'request-1', subject: 'Working reference correction', message: 'Please clarify the collection date in the working reference.', status: 'Open', createdAt: 'Today, 08:45' },
  { id: 'request-2', subject: 'Handbook access', message: 'The latest handbook is now available to the project team.', status: 'Replied', createdAt: 'Yesterday, 11:15', reply: 'Access has been confirmed.' }
]
export const charts: DashboardChartView[] = [{
  key: 'Activity this week', sectionType: 'TREND_CHART', visualType: 'BAR', metric: 'COUNT', source: 'Fixture activity',
  titleKey: 'fixture.activity', labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'], series: [{ key: 'Updates', values: [3, 5, 4, 6, 2] }], data: [], empty: false
}]
export const quickActions = [
  { id: 'MediaBrowse', title: 'Explore collections', description: 'Open collections and supporting materials.', action: 'Browse' },
  { id: 'ActiveWorkspace', title: 'Your current work', description: 'Review assigned work and its latest context.', action: 'Open workspace' },
  { id: 'TwoPaneWorkspace', title: 'Requests', description: 'Create a request and review previous replies.', action: 'View requests' }
]
export const capabilities = [
  { title: 'Collections', description: 'Browse curated supporting material.' }, { title: 'Work', description: 'Keep current context close at hand.' },
  { title: 'Requests', description: 'Record questions and follow up on replies.' }, { title: 'Updates', description: 'Find recent changes and notices.' }
]
export const announcements = [{ id: 'notice-1', title: 'Handbook edition 3', content: 'The revised handbook is available in Guides.' }, { id: 'notice-2', title: 'Collection notes', content: 'Recent observations have been added to the current collection.' }]

const dateFormat = new Intl.DateTimeFormat('zh-CN', {
  timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hour12: false
})
export function localTime(value: string) { return dateFormat.format(new Date(value)) }

// Completed-first input deliberately exercises task priority, not arrival order.
export const reservations = [
  { id: 'past-1', name: 'Riverside visit', actionable: false, status: 'Completed', at: '2026-10-08T08:30:00Z', instructions: '' },
  { id: 'current-1', name: 'Community visit', actionable: true, status: 'Reserved', at: '2026-10-10T08:30:00Z', instructions: 'Use the east entrance and bring the confirmation for this reservation.' },
  { id: 'past-2', name: 'City visit', actionable: false, status: 'Cancelled', at: '2026-10-09T09:00:00Z', instructions: '' }
]
export const reviewWork: WorkItem[] = [{
  id: 'review-1', title: 'Collection publication', status: 'Awaiting review', owner: 'Jamie Lee',
  updatedAt: localTime('2026-10-10T07:45:00Z'), summary: 'A revised collection awaits a publication decision.',
  details: [{ label: 'Submitted evidence', value: 'Revision 3 includes the corrected collection date and two supporting observations.' },
    { label: 'Review criterion', value: 'Confirm the corrected date against the supplied observations.' }],
  history: [{ title: 'Revision submitted', date: localTime('2026-10-10T07:45:00Z'), description: 'The editor supplied the corrected date and supporting observations.' }],
  actions: [{ id: 'approve', label: 'Approve', primary: true }, { id: 'request-changes', label: 'Request changes' }]
}]
