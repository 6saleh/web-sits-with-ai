/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_ENABLE_MOCKS: string
  // يمكنك إضافة أي متغيرات بيئة أخرى هنا
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
