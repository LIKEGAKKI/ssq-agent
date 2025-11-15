import js from '@eslint/js'
import pluginVue from 'eslint-plugin-vue'

/**
 * ESLint 9.x 扁平化配置
 */
export default [
  // 基础推荐配置
  js.configs.recommended,
  ...pluginVue.configs['flat/recommended'],

  // 全局配置
  {
    files: ['**/*.{js,mjs,cjs,ts,tsx,vue}'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      globals: {
        // 浏览器环境
        window: 'readonly',
        document: 'readonly',
        navigator: 'readonly',
        console: 'readonly',
        // Node环境
        process: 'readonly',
        module: 'readonly',
        require: 'readonly',
        // Vue自动导入的全局变量
        ref: 'readonly',
        computed: 'readonly',
        reactive: 'readonly',
        watch: 'readonly',
        watchEffect: 'readonly',
        onMounted: 'readonly',
        onUnmounted: 'readonly',
        onBeforeMount: 'readonly',
        onBeforeUnmount: 'readonly',
        defineProps: 'readonly',
        defineEmits: 'readonly',
        defineExpose: 'readonly',
        withDefaults: 'readonly'
      }
    },
    rules: {
      // Vue规则
      'vue/multi-word-component-names': 'off',
      'vue/no-v-html': 'warn',

      // 通用规则
      'no-console': 'warn',
      'no-debugger': 'warn',
      'no-unused-vars': 'warn',
      'no-undef': 'warn'
    }
  },

  // 忽略文件
  {
    ignores: [
      'node_modules/**',
      'dist/**',
      'public/**',
      '*.config.js',
      '*.config.ts',
      '.eslintrc.cjs',
      '.eslintrc-auto-import.json',
      'src/auto-imports.d.ts',
      'src/components.d.ts'
    ]
  }
]
