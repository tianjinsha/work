import vue from 'eslint-plugin-vue'

export default [
  ...vue.configs['flat/recommended'],
  {
    files: ['**/*.{js,vue}'],
    languageOptions: { ecmaVersion: 'latest', sourceType: 'module' },
    rules: {
      'no-unused-vars': ['error', { argsIgnorePattern: '^_', caughtErrors: 'all', caughtErrorsIgnorePattern: '^_' }],
      'vue/multi-word-component-names': 'off'
    }
  },
  { ignores: ['dist'] }
]
