import { config } from '@vue/test-utils'

config.global.stubs = {
  ...config.global.stubs,
  RouterLink: {
    props: ['to'],
    template: '<a :href="to" :to="to"><slot /></a>',
  },
}
