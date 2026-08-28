import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import ProgressBar from '@/components/common/ProgressBar.vue'

describe('ProgressBar', () => {
  it('clamps percentages above one hundred', () => {
    const wrapper = mount(ProgressBar, { props: { value: 140 } })
    expect(wrapper.text()).toContain('100%')
    expect(wrapper.find('[style]').attributes('style')).toContain('width: 100%')
  })
})
