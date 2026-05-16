import { useEffect, useState } from 'react'
import { Button, Card, Spin, App } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import * as api from '../services/api'
import type { StatsOverview, StatsDistribution, DistributionItem } from '../types'

export default function StatsPage() {
  const { message } = App.useApp()
  const [overview, setOverview] = useState<StatsOverview | null>(null)
  const [distribution, setDistribution] = useState<StatsDistribution | null>(null)
  const [loading, setLoading] = useState(true)
  const [aiAnalysis, setAiAnalysis] = useState<string | null>(null)
  const [aiLoading, setAiLoading] = useState(false)
  const [aiConfigured, setAiConfigured] = useState(false)

  useEffect(() => {
    Promise.all([
      api.getStatsOverview(),
      api.getStatsDistribution(),
      api.aiStatus(),
    ]).then(([o, d, status]) => {
      setOverview(o)
      setDistribution(d)
      setAiConfigured(status.configured)
    }).finally(() => setLoading(false))
  }, [])

  const handleAiAnalyze = async () => {
    if (!aiConfigured) {
      message.warning('AI服务未配置，请联系管理员')
      return
    }
    setAiLoading(true)
    try {
      const result = await api.aiAnalyzeStats()
      setAiAnalysis(result.analysis)
    } catch (err: any) {
      message.error(err.message || '分析失败')
    } finally {
      setAiLoading(false)
    }
  }

  if (loading) {
    return (
      <div style={{ textAlign: 'center', paddingTop: 60, color: '#999' }}>
        加载中...
      </div>
    )
  }

  const masteryLabels = ['未掌握', '有点印象', '基本掌握', '完全掌握']
  const masteryColors = ['#ff4d4f', '#faad14', '#1677ff', '#52c41a']

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <div className="stat-grid">
        <div className="stat-item">
          <div className="stat-value">{overview?.total_questions || 0}</div>
          <div className="stat-label">总题数</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#3f8600' }}>{overview?.practiced_count || 0}</div>
          <div className="stat-label">已练习</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#cf1322' }}>{overview?.wrong_questions || 0}</div>
          <div className="stat-label">错题数</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#722ed1' }}>{overview?.mastered_count || 0}</div>
          <div className="stat-label">已掌握</div>
        </div>
      </div>

      <div style={{ marginTop: 16 }}>
        <div className="mobile-card" style={{ marginBottom: 12 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <div style={{ fontSize: 15, fontWeight: 600 }}>智能分析</div>
            <Button
              type="primary"
              icon={<SearchOutlined />}
              loading={aiLoading}
              disabled={!aiConfigured}
              onClick={handleAiAnalyze}
              size="small"
            >
              {aiConfigured ? (aiLoading ? '分析中...' : 'AI分析') : '未配置'}
            </Button>
          </div>
          {aiAnalysis ? (
            <div style={{ fontSize: 13, lineHeight: 1.8, color: '#555', padding: 12, background: '#fafafa', borderRadius: 8 }}>
              {aiAnalysis}
            </div>
          ) : (
            <div style={{ color: '#999', fontSize: 13, textAlign: 'center', padding: 20 }}>
              {aiConfigured ? '点击上方按钮获取AI智能分析' : 'AI服务未配置'}
            </div>
          )}
        </div>

        <div className="mobile-card" style={{ marginBottom: 12 }}>
          <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>分类分布</div>
          {distribution?.category_distribution && distribution.category_distribution.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {distribution.category_distribution.map((item, i) => {
                const maxCount = Math.max(...distribution.category_distribution.map((d) => d.count))
                const percent = maxCount > 0 ? (item.count / maxCount) * 100 : 0
                return (
                  <div key={i}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 4 }}>
                      <span>{item.label}</span>
                      <span style={{ color: '#999' }}>{item.count} 题</span>
                    </div>
                    <div style={{ height: 16, background: '#f0f0f0', borderRadius: 8, overflow: 'hidden' }}>
                      <div style={{
                        height: '100%', width: `${percent}%`,
                        background: '#1677ff', borderRadius: 8,
                        transition: 'width 0.5s',
                      }} />
                    </div>
                  </div>
                )
              })}
            </div>
          ) : (
            <div style={{ color: '#999', fontSize: 13 }}>暂无数据</div>
          )}
        </div>

        <div className="mobile-card">
          <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>掌握程度分布</div>
          {distribution?.mastery_distribution && distribution.mastery_distribution.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {distribution.mastery_distribution.map((item, i) => {
                const maxCount = Math.max(...distribution.mastery_distribution.map((d) => d.count))
                const percent = maxCount > 0 ? (item.count / maxCount) * 100 : 0
                return (
                  <div key={i}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 4 }}>
                      <span>{masteryLabels[i]}</span>
                      <span style={{ color: '#999' }}>{item.count} 题</span>
                    </div>
                    <div style={{ height: 16, background: '#f0f0f0', borderRadius: 8, overflow: 'hidden' }}>
                      <div style={{
                        height: '100%', width: `${percent}%`,
                        background: masteryColors[i], borderRadius: 8,
                        transition: 'width 0.5s',
                      }} />
                    </div>
                  </div>
                )
              })}
            </div>
          ) : (
            <div style={{ color: '#999', fontSize: 13 }}>暂无数据</div>
          )}
        </div>
      </div>
    </div>
  )
}
