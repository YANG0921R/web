import { useState } from 'react'
import { Form, Button, App } from 'antd'
import * as api from '../services/api'
import type { OcrQuestion } from '../types'
import OcrUploader from '../components/OcrUploader'
import QuestionForm from '../components/QuestionForm'
import QuestionCardList from '../components/QuestionCardList'

interface QuestionFormData {
  type: string
  category: string
  stem: string
  options: string[]
  answer: string
  explanation: string
}

export default function CollectPage() {
  const { message } = App.useApp()
  const [form] = Form.useForm()
  const [ocrLoading, setOcrLoading] = useState(false)
  const [ocrProgress, setOcrProgress] = useState(0)
  const [saving, setSaving] = useState(false)
  const [multiMode, setMultiMode] = useState(false)
  const [recognizedQuestions, setRecognizedQuestions] = useState<OcrQuestion[]>([])
  const [editingQuestions, setEditingQuestions] = useState<QuestionFormData[]>([])
  const [detectedTables, setDetectedTables] = useState<string[][][]>([])
  const [resetKey, setResetKey] = useState(0)

  const handleOcr = async (file: File) => {
    setOcrLoading(true)
    setOcrProgress(10)
    setDetectedTables([])
    try {
      const result = await api.ocrRecognize(file, multiMode)
      setOcrProgress(100)

      if (result.parsed.tables && result.parsed.tables.length > 0) {
        setDetectedTables([result.parsed.tables])
        setEditingQuestions([{
          type: 'single',
          category: '未分类',
          stem: result.parsed.stem || '',
          options: [],
          answer: '',
          explanation: '',
        }])
        message.success(`检测到表格，共 ${result.parsed.tables.length} 个表格`)
        return
      }

      if (multiMode && result.parsed.questions && result.parsed.questions.length > 0) {
        const questions = result.parsed.questions
        setRecognizedQuestions(questions)
        setEditingQuestions(questions.map(q => ({
          type: q.question_type || (q.options?.length ? 'single' : 'fill'),
          category: '未分类',
          stem: q.stem,
          options: q.options || [],
          answer: q.answer,
          explanation: q.explanation,
        })))
        message.success(`OCR 识别完成，共检测到 ${questions.length} 道题目`)
      } else if (result.parsed.stem) {
        setRecognizedQuestions([])
        const detectedType = result.parsed.question_type || (result.parsed.options?.length ? 'single' : 'fill')
        setEditingQuestions([{
          type: detectedType,
          category: '未分类',
          stem: result.parsed.stem || '',
          options: result.parsed.options || [],
          answer: result.parsed.answer || '',
          explanation: result.parsed.explanation || '',
        }])
        const p = result.parsed
        form.setFieldsValue({
          type: detectedType,
          category: '未分类',
          stem: p.stem,
          options: p.options && p.options.length > 0 ? p.options : undefined,
          answer: p.answer,
          explanation: p.explanation,
        })
        const msgs = ['OCR 识别完成']
        if (p.answer) {
          msgs.push(`已自动检测答案: ${p.answer}`)
        }
        if (p.question_type) {
          const typeMap: Record<string, string> = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题', essay: '简答题' }
          msgs.push(`题型: ${typeMap[p.question_type] || p.question_type}`)
        }
        message.success(msgs.join('，'))
      } else {
        message.warning('未识别到有效题目，请手动输入')
        setRecognizedQuestions([])
        setEditingQuestions([{
          type: 'single',
          category: '未分类',
          stem: '',
          options: [],
          answer: '',
          explanation: '',
        }])
      }
    } catch (err: any) {
      message.error(err.message || 'OCR 识别失败')
    } finally {
      setOcrLoading(false)
      setOcrProgress(0)
    }
  }

  const updateEditingQuestion = (index: number, field: string, value: any) => {
    setEditingQuestions(prev => {
      const updated = [...prev]
      updated[index] = { ...updated[index], [field]: value }
      return updated
    })
  }

  const addEmptyQuestion = () => {
    setEditingQuestions(prev => [...prev, {
      type: 'single',
      category: '未分类',
      stem: '',
      options: [],
      answer: '',
      explanation: '',
    }])
  }

  const removeQuestion = (index: number) => {
    setEditingQuestions(prev => prev.filter((_, i) => i !== index))
  }

  const handleSaveAll = async () => {
    setSaving(true)
    let successCount = 0
    let failCount = 0

    try {
      for (const q of editingQuestions) {
        if (!q.stem?.trim()) {
          failCount++
          continue
        }
        await api.createQuestion({
          type: q.type || 'single',
          category: q.category || '未分类',
          stem: q.stem,
          options: q.options || [],
          answer: q.answer || '',
          explanation: q.explanation || '',
        })
        successCount++
      }

      if (successCount > 0) {
        message.success(`成功保存 ${successCount} 道题目${failCount > 0 ? `，${failCount} 道跳过` : ''}`)
        form.resetFields()
        setRecognizedQuestions([])
        setEditingQuestions([{
          type: 'single',
          category: '未分类',
          stem: '',
          options: [],
          answer: '',
          explanation: '',
        }])
        setResetKey(prev => prev + 1)
      } else {
        message.warning('没有可保存的题目')
      }
    } catch (err: any) {
      message.error(err.message || '保存失败')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <OcrUploader
        multiMode={multiMode}
        onMultiModeChange={setMultiMode}
        onOcrComplete={() => {}}
        onOcrStart={handleOcr}
        loading={ocrLoading}
        progress={ocrProgress}
        resetKey={resetKey}
      />

      {multiMode ? (
        <div>
          <QuestionCardList
            questions={editingQuestions}
            onChange={updateEditingQuestion}
            onRemove={removeQuestion}
            onAdd={addEmptyQuestion}
          />
          <Button type="primary" onClick={handleSaveAll} loading={saving} block size="large" disabled={editingQuestions.length === 0}>
            保存全部题目 ({editingQuestions.length})
          </Button>
        </div>
      ) : (
        <QuestionForm
          form={form}
          detectedTables={detectedTables}
          onSave={handleSaveAll}
          saving={saving}
          onValuesChange={(_, allValues) => {
            setEditingQuestions([{
              type: allValues.type || 'single',
              category: allValues.category || '未分类',
              stem: allValues.stem || '',
              options: allValues.options || [],
              answer: allValues.answer || '',
              explanation: allValues.explanation || '',
            }])
          }}
        />
      )}
    </div>
  )
}