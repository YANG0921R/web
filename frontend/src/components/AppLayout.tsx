import { useMemo } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import {
  HomeOutlined, FileAddOutlined, EditOutlined,
  BookOutlined, BarChartOutlined,
} from '@ant-design/icons'

interface TabItem {
  key: string
  icon: React.ReactNode
  label: string
}

const tabs: TabItem[] = [
  { key: '/', icon: <HomeOutlined />, label: '首页' },
  { key: '/collect', icon: <FileAddOutlined />, label: '收录' },
  { key: '/practice', icon: <EditOutlined />, label: '练习' },
  { key: '/bank', icon: <BookOutlined />, label: '题库' },
  { key: '/stats', icon: <BarChartOutlined />, label: '统计' },
]

const tabLabels: Record<string, string> = {
  '/': '首页',
  '/collect': '收录题目',
  '/practice': '刷题练习',
  '/review': '错题复习',
  '/bank': '题库',
  '/stats': '数据统计',
  '/import': '导入题目',
  '/plan': '学习计划',
}

export default function AppLayout() {
  const navigate = useNavigate()
  const location = useLocation()

  const pageTitle = useMemo(() => {
    const path = location.pathname
    if (path.startsWith('/review')) return '错题复习'
    return tabLabels[path] || '收题本'
  }, [location.pathname])

  const showBack = location.pathname.startsWith('/review')

  return (
    <div style={{ minHeight: '100vh', maxWidth: 480, margin: '0 auto', background: '#f5f5f5', position: 'relative' }}>
      <div style={{
        position: 'sticky', top: 0, zIndex: 100,
        background: '#fff', padding: '12px 16px',
        borderBottom: '1px solid #f0f0f0',
        display: 'flex', alignItems: 'center',
        minHeight: 48,
      }}>
        {showBack && (
          <span
            onClick={() => navigate(-1)}
            style={{ fontSize: 20, marginRight: 12, cursor: 'pointer', color: '#1677ff', lineHeight: 1 }}
          >
            ←
          </span>
        )}
        <span style={{ fontSize: 18, fontWeight: 600, color: '#1a1a1a' }}>{pageTitle}</span>
      </div>

      <div style={{ paddingBottom: 64, minHeight: 'calc(100vh - 48px)' }}>
        <Outlet />
      </div>

      <div style={{
        position: 'fixed', bottom: 0, left: 0, right: 0, zIndex: 100,
        background: '#fff', borderTop: '1px solid #f0f0f0',
        display: 'flex', height: 56,
        maxWidth: 480, margin: '0 auto',
      }}>
        {tabs.map((tab) => {
          const isActive = location.pathname === tab.key || (
            tab.key !== '/' && location.pathname.startsWith(tab.key)
          )
          return (
            <div
              key={tab.key}
              onClick={() => navigate(tab.key)}
              style={{
                flex: 1, display: 'flex', flexDirection: 'column',
                alignItems: 'center', justifyContent: 'center',
                cursor: 'pointer', gap: 2,
                color: isActive ? '#1677ff' : '#8c8c8c',
                transition: 'color 0.15s',
              }}
            >
              <span style={{ fontSize: 22, lineHeight: 1 }}>
                {tab.icon}
              </span>
              <span style={{ fontSize: 10, lineHeight: 1.2 }}>{tab.label}</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
