import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ConfigProvider, App } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import './styles/global.css'
import AppLayout from './components/AppLayout'
import HomePage from './pages/HomePage'
import CollectPage from './pages/CollectPage'
import PracticePage from './pages/PracticePage'
import ReviewPage from './pages/ReviewPage'
import BankPage from './pages/BankPage'
import StatsPage from './pages/StatsPage'
import ImportPage from './pages/ImportPage'
import PlanPage from './pages/PlanPage'

export default function AppRoot() {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          borderRadius: 8,
          colorPrimary: '#1677ff',
        },
      }}
    >
      <App>
        <BrowserRouter>
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<HomePage />} />
              <Route path="/collect" element={<CollectPage />} />
              <Route path="/practice" element={<PracticePage />} />
              <Route path="/review" element={<ReviewPage />} />
              <Route path="/bank" element={<BankPage />} />
              <Route path="/stats" element={<StatsPage />} />
              <Route path="/import" element={<ImportPage />} />
              <Route path="/plan" element={<PlanPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </App>
    </ConfigProvider>
  )
}
