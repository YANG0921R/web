import { useState, useEffect } from 'react'
import { Button, Modal, Form, Input, Checkbox, Progress, App, Empty, Popconfirm, List } from 'antd'
import { PlusOutlined, LeftOutlined, RightOutlined, DeleteOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'
import * as api from '../services/api'
import type { StudyPlan, StudyPlanStats } from '../types'

export default function PlanPage() {
  const { message } = App.useApp()
  const [selectedDate, setSelectedDate] = useState(dayjs().format('YYYY-MM-DD'))
  const [plans, setPlans] = useState<StudyPlan[]>([])
  const [stats, setStats] = useState<StudyPlanStats>({ total: 0, completed: 0, percent: 0 })
  const [loading, setLoading] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [form] = Form.useForm()

  const fetchPlans = async () => {
    setLoading(true)
    try {
      const result = await api.getPlansByDate(selectedDate)
      setPlans(result.items)
      setStats(result.stats)
    } catch {
      // ignore
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchPlans() }, [selectedDate])

  const handleAdd = async () => {
    try {
      const values = await form.validateFields()
      await api.createPlan({ date: selectedDate, title: values.title, description: values.description || '' })
      message.success('计划已添加')
      setModalOpen(false)
      form.resetFields()
      fetchPlans()
    } catch (e: any) {
      if (e.errorFields) return
      message.error(e.message || '添加失败')
    }
  }

  const handleToggle = async (id: number) => {
    try {
      await api.togglePlan(id)
      fetchPlans()
    } catch (e: any) {
      message.error(e.message || '操作失败')
    }
  }

  const handleDelete = async (id: number) => {
    try {
      await api.deletePlan(id)
      message.success('已删除')
      fetchPlans()
    } catch (e: any) {
      message.error(e.message || '删除失败')
    }
  }

  const navigateDay = (offset: number) => {
    setSelectedDate(dayjs(selectedDate).add(offset, 'day').format('YYYY-MM-DD'))
  }

  const isToday = selectedDate === dayjs().format('YYYY-MM-DD')

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <div className="mobile-card" style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Button type="text" icon={<LeftOutlined />} onClick={() => navigateDay(-1)} />
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: 16, fontWeight: 600 }}>{dayjs(selectedDate).format('MM月DD日')}</div>
            <div style={{ fontSize: 12, color: '#999' }}>
              {isToday ? '今天' : dayjs(selectedDate).format('dddd')}
              {!isToday && (
                <Button type="link" size="small" onClick={() => setSelectedDate(dayjs().format('YYYY-MM-DD'))} style={{ padding: '0 4px' }}>
                  回到今天
                </Button>
              )}
            </div>
          </div>
          <Button type="text" icon={<RightOutlined />} onClick={() => navigateDay(1)} />
        </div>
      </div>

      <div className="mobile-card" style={{ marginBottom: 16 }}>
        <div style={{ display: 'flex', justifyContent: 'space-around', textAlign: 'center' }}>
          <div>
            <div style={{ fontSize: 24, fontWeight: 700, color: '#1677ff' }}>{stats.total}</div>
            <div style={{ fontSize: 12, color: '#999' }}>总计划</div>
          </div>
          <div>
            <div style={{ fontSize: 24, fontWeight: 700, color: '#52c41a' }}>{stats.completed}</div>
            <div style={{ fontSize: 12, color: '#999' }}>已完成</div>
          </div>
          <div>
            <div style={{ fontSize: 24, fontWeight: 700, color: stats.percent >= 80 ? '#52c41a' : '#faad14' }}>{stats.percent}%</div>
            <div style={{ fontSize: 12, color: '#999' }}>完成率</div>
          </div>
        </div>
        {stats.total > 0 && (
          <Progress percent={stats.percent} size="small" style={{ marginTop: 8 }} />
        )}
      </div>

      <Button
        type="primary"
        block
        icon={<PlusOutlined />}
        onClick={() => setModalOpen(true)}
        style={{ marginBottom: 16 }}
      >
        添加学习计划
      </Button>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>加载中...</div>
      ) : plans.length === 0 ? (
        <Empty description="暂无学习计划" style={{ padding: 40 }} />
      ) : (
        <List
          dataSource={plans}
          renderItem={(plan) => (
            <div className="mobile-card" style={{ marginBottom: 8, opacity: plan.completed ? 0.6 : 1 }}>
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
                <Checkbox
                  checked={plan.completed}
                  onChange={() => handleToggle(plan.id)}
                  style={{ marginTop: 3 }}
                />
                <div style={{ flex: 1 }}>
                  <div style={{
                    fontSize: 15,
                    fontWeight: 500,
                    textDecoration: plan.completed ? 'line-through' : 'none',
                    color: plan.completed ? '#999' : '#1a1a1a',
                  }}>
                    {plan.title}
                  </div>
                  {plan.description && (
                    <div style={{ fontSize: 13, color: '#666', marginTop: 4 }}>{plan.description}</div>
                  )}
                </div>
                <Popconfirm title="确定删除此计划？" onConfirm={() => handleDelete(plan.id)}>
                  <Button type="text" size="small" danger icon={<DeleteOutlined />} />
                </Popconfirm>
              </div>
            </div>
          )}
        />
      )}

      <Modal
        title="添加学习计划"
        open={modalOpen}
        onOk={handleAdd}
        onCancel={() => { setModalOpen(false); form.resetFields() }}
        okText="添加"
        cancelText="取消"
      >
        <Form form={form} layout="vertical">
          <Form.Item name="title" label="计划内容" rules={[{ required: true, message: '请输入计划内容' }]}>
            <Input placeholder="今天要学习什么？" />
          </Form.Item>
          <Form.Item name="description" label="详细描述">
            <Input.TextArea rows={3} placeholder="可选：写下具体的计划细节" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}