import { useEffect, useState } from 'react'
import { Button, Card, Tag, Progress, Modal, App, Empty, Spin } from 'antd'
import * as api from '../services/api'
import type { Question } from '../types'

const typeLabels: Record<string, string> = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', essay: '简答' }

export default function ReviewPage() {
  const { message } = App.useApp()
  const [questions, setQuestions] = useState<Question[]>([])
  const [loading, setLoading] = useState(true)

  const load = () => {
    setLoading(true)
    api.getQuestions({ page: 1, page_size: 200 })
      .then((res) => setQuestions(res.items.filter((q) => q.is_wrong)))
      .finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  const handleMastery = async (id: number, mastery: number, label: string) => {
    try {
      await api.updateMastery(id, mastery)
      await api.toggleWrong(id)
      message.success(label)
      setQuestions((prev) => prev.filter((q) => q.id !== id))
    } catch (err: any) {
      message.error(err.message || '操作失败')
    }
  }

  if (loading) {
    return (
      <div style={{ textAlign: 'center', paddingTop: 60, color: '#999' }}>
        加载中...
      </div>
    )
  }

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <div style={{ fontSize: 13, color: '#999', marginBottom: 12 }}>
        共 {questions.length} 道错题需要复习
      </div>
      {questions.length === 0 ? (
        <Empty description="暂无错题，继续保持！" />
      ) : (
        <div className="card-list">
          {questions.map((item) => (
            <div key={item.id} className="mobile-card">
              <div style={{ marginBottom: 8 }}>
                <span style={{
                  display: 'inline-block', padding: '2px 8px', borderRadius: 4,
                  background: '#fff1f0', color: '#cf1322', fontSize: 12, marginRight: 6,
                }}>
                  {typeLabels[item.type] || item.type}
                </span>
                <span style={{
                  display: 'inline-block', padding: '2px 8px', borderRadius: 4,
                  background: '#f5f5f5', color: '#666', fontSize: 12,
                }}>
                  {item.category}
                </span>
              </div>

              <div style={{ fontSize: 15, whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
                {item.stem}
              </div>

              {item.options.length > 0 && (
                <div style={{ marginTop: 8, fontSize: 13, color: '#555' }}>
                  {item.options.map((opt, i) => (
                    <div key={i} style={{ padding: '4px 0' }}>{opt}</div>
                  ))}
                </div>
              )}

              <div style={{
                marginTop: 10, padding: 10, borderRadius: 8,
                background: '#f6ffed', fontSize: 13,
              }}>
                <span style={{ color: '#52c41a', fontWeight: 600 }}>答案: </span>
                <span style={{ color: '#333' }}>{item.answer}</span>
              </div>

              {item.explanation && (
                <div style={{
                  marginTop: 6, padding: 10, borderRadius: 8,
                  background: '#fff7e6', fontSize: 13,
                }}>
                  <span style={{ color: '#d48806', fontWeight: 600 }}>解析: </span>
                  <span style={{ color: '#666' }}>{item.explanation}</span>
                </div>
              )}

              <div style={{ display: 'flex', gap: 10, marginTop: 12 }}>
                <Button
                  type="primary"
                  size="small"
                  style={{ flex: 1, borderRadius: 8 }}
                  onClick={() => handleMastery(item.id, 3, '已标记为掌握')}
                >
                  已掌握
                </Button>
                <Button
                  danger
                  size="small"
                  style={{ flex: 1, borderRadius: 8 }}
                  onClick={() => handleMastery(item.id, 0, '仍需复习')}
                >
                  仍需复习
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}