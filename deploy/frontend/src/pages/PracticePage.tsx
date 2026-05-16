import { useState } from 'react'
import { Form, Select, Button, Input, App } from 'antd'
import * as api from '../services/api'
import type { PracticeQuestion, PracticeResult } from '../types'

const typeLabels: Record<string, string> = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', essay: '简答' }

export default function PracticePage() {
  const { message } = App.useApp()
  const [step, setStep] = useState<'config' | 'doing' | 'result'>('config')
  const [questions, setQuestions] = useState<PracticeQuestion[]>([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [result, setResult] = useState<PracticeResult | null>(null)
  const [generating, setGenerating] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [configForm] = Form.useForm()

  const handleGenerate = async () => {
    const values = await configForm.validateFields()
    setGenerating(true)
    try {
      const res = await api.generatePractice({
        category: values.category || 'all',
        type: values.type || 'all',
        count: values.count || '10',
        scope: values.scope || 'all',
      })
      if (res.items.length === 0) {
        message.warning('没有符合条件的题目')
        return
      }
      setQuestions(res.items)
      setAnswers({})
      setCurrentIndex(0)
      setStep('doing')
    } catch (err: any) {
      message.error(err.message || '组卷失败')
    } finally {
      setGenerating(false)
    }
  }

  const handleSubmit = async () => {
    if (Object.keys(answers).length < questions.length) {
      message.warning('还有题目未作答')
      return
    }
    setSubmitting(true)
    try {
      const ids = questions.map((q) => q.id)
      const ans = questions.map((q) => answers[q.id] || '')
      const res = await api.submitPractice(ids, ans)
      setResult(res)
      setStep('result')
    } catch (err: any) {
      message.error(err.message || '提交失败')
    } finally {
      setSubmitting(false)
    }
  }

  const handlePrev = () => {
    if (currentIndex > 0) setCurrentIndex(currentIndex - 1)
  }

  const handleNext = () => {
    if (currentIndex < questions.length - 1) setCurrentIndex(currentIndex + 1)
  }

  if (step === 'config') {
    return (
      <div style={{ padding: 12, paddingBottom: 64 }}>
        <div className="mobile-card">
          <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 16 }}>组卷设置</div>
          <Form form={configForm} layout="vertical" initialValues={{ category: 'all', type: 'all', count: '10', scope: 'all' }}>
            <Form.Item name="category" label="分类">
              <Select>
                <Select.Option value="all">全部</Select.Option>
              </Select>
            </Form.Item>
            <Form.Item name="type" label="题型">
              <Select>
                <Select.Option value="all">全部</Select.Option>
                <Select.Option value="single">单选</Select.Option>
                <Select.Option value="multiple">多选</Select.Option>
                <Select.Option value="judge">判断</Select.Option>
                <Select.Option value="fill">填空</Select.Option>
                <Select.Option value="essay">简答</Select.Option>
              </Select>
            </Form.Item>
            <Form.Item name="count" label="题目数量">
              <Select>
                <Select.Option value="5">5 题</Select.Option>
                <Select.Option value="10">10 题</Select.Option>
                <Select.Option value="20">20 题</Select.Option>
                <Select.Option value="all">全部</Select.Option>
              </Select>
            </Form.Item>
            <Form.Item name="scope" label="出题范围">
              <Select>
                <Select.Option value="all">全部题目</Select.Option>
                <Select.Option value="wrong">错题</Select.Option>
                <Select.Option value="new">未练习</Select.Option>
              </Select>
            </Form.Item>
            <Button type="primary" onClick={handleGenerate} loading={generating} block size="large">
              开始答题
            </Button>
          </Form>
        </div>
      </div>
    )
  }

  if (step === 'result' && result) {
    return (
      <div style={{ padding: 12, paddingBottom: 64 }}>
        <div className="mobile-card" style={{ textAlign: 'center', padding: '32px 16px' }}>
          <div style={{ fontSize: 48, marginBottom: 12 }}>
            {result.score >= 60 ? '🎉' : '😅'}
          </div>
          <div style={{ fontSize: 20, fontWeight: 700, color: result.score >= 60 ? '#3f8600' : '#cf1322' }}>
            {result.score} 分
          </div>
          <div style={{ fontSize: 13, color: '#666', marginTop: 8 }}>
            共 {result.total} 题 · 正确 {result.correct} 题 · 错误 {result.incorrect} 题
          </div>
          <div style={{ fontSize: 13, color: '#722ed1', marginTop: 4 }}>
            连续学习 {result.streak} 天
          </div>
          <Button type="primary" onClick={() => setStep('config')} block size="large" style={{ marginTop: 20 }}>
            再来一次
          </Button>
        </div>
      </div>
    )
  }

  const currentQ = questions[currentIndex]
  const progress = Math.round(((currentIndex + 1) / questions.length) * 100)

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <div style={{ marginBottom: 12 }}>
        <div style={{
          height: 6, background: '#f0f0f0', borderRadius: 3, overflow: 'hidden',
        }}>
          <div style={{
            height: '100%', width: `${progress}%`,
            background: '#1677ff', borderRadius: 3,
            transition: 'width 0.3s',
          }} />
        </div>
        <div style={{ fontSize: 12, color: '#999', textAlign: 'right', marginTop: 4 }}>
          {currentIndex + 1} / {questions.length}
        </div>
      </div>

      <div className="mobile-card">
        <div style={{ marginBottom: 8 }}>
          <span style={{
            display: 'inline-block', padding: '2px 8px', borderRadius: 4,
            background: '#e6f4ff', color: '#1677ff', fontSize: 12, marginRight: 6,
          }}>
            {typeLabels[currentQ?.type] || currentQ?.type}
          </span>
          <span style={{
            display: 'inline-block', padding: '2px 8px', borderRadius: 4,
            background: '#f5f5f5', color: '#666', fontSize: 12,
          }}>
            {currentQ?.category}
          </span>
        </div>

        <div style={{ fontSize: 16, lineHeight: 1.6, whiteSpace: 'pre-wrap', marginBottom: 16 }}>
          {currentQ?.stem}
        </div>

        {currentQ?.options && currentQ.options.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {currentQ.options.map((opt, i) => {
              const val = String.fromCharCode(65 + i)
              const selected = answers[currentQ.id] === val
              return (
                <div
                  key={i}
                  onClick={() => setAnswers({ ...answers, [currentQ.id]: val })}
                  style={{
                    padding: '12px 16px', borderRadius: 10,
                    border: selected ? '2px solid #1677ff' : '2px solid #f0f0f0',
                    background: selected ? '#e6f4ff' : '#fff',
                    fontSize: 15, cursor: 'pointer',
                    transition: 'all 0.15s',
                  }}
                >
                  {opt}
                </div>
              )
            })}
          </div>
        ) : (
          <Input.TextArea
            rows={3}
            value={answers[currentQ?.id] || ''}
            onChange={(e) => setAnswers({ ...answers, [currentQ.id]: e.target.value })}
            placeholder="请输入你的答案"
            style={{ borderRadius: 10 }}
          />
        )}

        <div style={{ display: 'flex', gap: 10, marginTop: 20 }}>
          <Button
            disabled={currentIndex === 0}
            onClick={handlePrev}
            style={{ flex: 1, height: 44, borderRadius: 10 }}
          >
            上一题
          </Button>
          {currentIndex < questions.length - 1 ? (
            <Button type="primary" onClick={handleNext} style={{ flex: 1, height: 44, borderRadius: 10 }}>
              下一题
            </Button>
          ) : (
            <Button type="primary" onClick={handleSubmit} loading={submitting} style={{ flex: 1, height: 44, borderRadius: 10 }}>
              交卷
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}
