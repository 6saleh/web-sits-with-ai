import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useMessageStore = defineStore('message', () => {
  const text = ref('')
  const type = ref<'success' | 'error' | 'info'>('info')
  const timeoutId = ref<ReturnType<typeof setTimeout> | null>(null) // هنا هو التصحيح
  const isVisible = ref(false)
  let timeoutId: number | null = null;

  function showMessage(messageText: string, messageType: 'success' | 'error' | 'info' = 'info', duration: number = 3000) {
    if (timeoutId) {
      clearTimeout(timeoutId);
    }
    text.value = messageText;
    type.value = messageType;
    isVisible.value = true;
    timeoutId = setTimeout(() => {
      clearMessage();
    }, duration);
  }

  function clearMessage() {
    text.value = '';
    isVisible.value = false;
    if (timeoutId) {
      clearTimeout(timeoutId);
      timeoutId = null;
    }
  }

  return {
    text,
    type,
    isVisible,
    showMessage,
    clearMessage,
  }
})
