import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  FileAddOutlined, EditOutlined, BookOutlined,
  DownloadOutlined, UploadOutlined, CalendarOutlined,
} from '@ant-design/icons'
import * as api from '../services/api'
import type { StatsOverview, DistributionItem } from '../types'

const typeLabels: Record<string, string> = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', essay: '简答' }

export default function HomePage() {
  const navigate = useNavigate()
  const [stats, setStats] = useState<StatsOverview | null>(null)
  const [recent, setRecent] = useState<{ id: number; type: string; category: string; stem: string }[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.getStatsOverview(),
      api.getQuestions({ page: 1, page_size: 5 }),
    ]).then(([s, q]) => {
      setStats(s)
      setRecent(q.items)
    }).finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="page" style={{ textAlign: 'center', paddingTop: 60, color: '#999' }}>
        加载中...
      </div>
    )
  }

  return (
    <div className="page" style={{ paddingTop: 12 }}>
      <div className="stat-grid">
        <div className="stat-item">
          <div className="stat-value">{stats?.total_questions || 0}</div>
          <div className="stat-label">总题数</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#cf1322' }}>{stats?.wrong_questions || 0}</div>
          <div className="stat-label">错题数</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#3f8600' }}>{stats?.mastery_percent || 0}%</div>
          <div className="stat-label">掌握率</div>
        </div>
        <div className="stat-item">
          <div className="stat-value" style={{ color: '#722ed1' }}>{stats?.streak || 0}</div>
          <div className="stat-label">连续学习(天)</div>
        </div>
      </div>

      <div style={{ marginTop: 16 }}>
        <div className="action-grid">
          <button className="action-btn" onClick={() => navigate('/collect')}>
            <FileAddOutlined className="icon" />
            <span className="label">拍照录入</span>
          </button>
          <button className="action-btn" onClick={() => navigate('/practice')}>
            <EditOutlined className="icon" />
            <span className="label">开始刷题</span>
          </button>
          <button className="action-btn" onClick={() => navigate('/review')}>
            <BookOutlined className="icon" />
            <span className="label">复习错题</span>
          </button>
          <button className="action-btn" onClick={() => api.exportPdf().catch((e) => {})}>
            <DownloadOutlined className="icon" />
            <span className="label">导出 PDF</span>
          </button>
          <button className="action-btn" onClick={() => navigate('/import')}>
            <UploadOutlined className="icon" />
            <span className="label">导入题目</span>
          </button>
          <button className="action-btn" onClick={() => navigate('/plan')}>
            <CalendarOutlined className="icon" />
            <span className="label">学习计划</span>
          </button>
        </div>
      </div>

      <div className="mobile-card" style={{ marginTop: 16 }}>
        <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>最近题目</div>
        {recent.length === 0 ? (
          <div style={{ color: '#999', fontSize: 13, padding: '12px 0', textAlign: 'center' }}>暂无题目，快去收录吧</div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            {recent.map((item) => (
              <div
                key={item.id}
                style={{
                  padding: '10px 0', borderBottom: '1px solid #f5f5f5',
                  fontSize: 13, color: '#333',
                }}
              >
                <span style={{
                  display: 'inline-block', padding: '1px 6px', borderRadius: 4,
                  background: '#e6f4ff', color: '#1677ff', fontSize: 11, marginRight: 6,
                }}>
                  {typeLabels[item.type] || item.type}
                </span>
                <span style={{
                  display: 'inline-block', padding: '1px 6px', borderRadius: 4,
                  background: '#f5f5f5', color: '#666', fontSize: 11, marginRight: 6,
                }}>
                  {item.category}
                </span>
                {item.stem.substring(0, 30)}{item.stem.length > 30 ? '...' : ''}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
