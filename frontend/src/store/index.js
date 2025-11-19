import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    traceId: '',
    currentTitle: '信鉴-算域-隐私计算沙箱',
    wizardStep: 1,
    uploadedFile: null,
    selectedTemplateId: 1,
    execution: null,
    loading: false,
    error: ''
  }),
  actions: {
    setTraceId(id) { this.traceId = id },
    setTitle(t) { this.currentTitle = t },
    nextStep() { if (this.wizardStep < 3) this.wizardStep++ },
    prevStep() { if (this.wizardStep > 1) this.wizardStep-- },
    setUploadedFile(f) { this.uploadedFile = f },
    setTemplate(id) { this.selectedTemplateId = id },
    setExecution(e) { this.execution = e },
    setLoading(v) { this.loading = v },
    setError(e) { this.error = e }
  }
})
