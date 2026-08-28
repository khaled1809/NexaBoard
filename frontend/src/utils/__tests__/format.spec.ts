import { describe, expect, it } from 'vitest'

import { isOverdue, priorityLabels, projectStatusLabels } from '@/utils/format'

describe('format helpers', () => {
  it('exposes the French labels used by the interface', () => {
    expect(projectStatusLabels.ACTIVE).toBe('Actif')
    expect(priorityLabels.URGENT).toBe('Urgente')
  })

  it('never marks a completed task as overdue', () => {
    expect(isOverdue('2020-01-01', 'DONE')).toBe(false)
  })
})
