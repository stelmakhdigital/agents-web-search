import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    environment: 'node',
    include: ['test/**/*.test.ts'],
    // PI_YOLO=1 в оболочке (запуск тестов из-под `pi --yolo`) короткозамыкает
    // approve, и проверки fail-closed молча проверяли бы «разрешено».
    env: { PI_YOLO: '' },
  },
})
