import { useEffect, useState } from 'react'
import { Input, Select, Button, Tag, Empty, App, Modal, Form, Checkbox, Dropdown } from 'antd'
import { SearchOutlined, DownloadOutlined, LeftOutlined, RightOutlined, EditOutlined, CheckSquareOutlined } from '@ant-design/icons'
import * as api from '../services/api'
import type { Question, Category } from '../types'

const typeLabels: Record<string, string> = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', essay: '简答' }

export default function BankPage() {
  const { message } = App.useApp()
  const [questions, setQuestions] = useState<Question[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const pageSize = 15

  const [editModalOpen, setEditModalOpen] = useState(false)
  const [editingQuestion, setEditingQuestion] = useState<Question | null>(null)
  const [saving, setSaving] = useState(false)
  const [editForm] = Form.useForm()

  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set())
  const [exportCategoryOpen, setExportCategoryOpen] = useState(false)
  const [exportCategory, setExportCategory] = useState('')
  const [categories, setCategories] = useState<Category[]>([])

  const load = () => {
    setLoading(true)
    api.getQuestions({
      page, page_size: pageSize,
      search: search || undefined,
      category: categoryFilter || undefined,
      question_type: typeFilter || undefined,
    })
      .then((res) => { setQuestions(res.items); setTotal(res.total) })
      .finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [page, categoryFilter, typeFilter])

  useEffect(() => {
    if (search) {
      const timer = setTimeout(() => { setPage(1); load() }, 400)
      return () => clearTimeout(timer)
    }
  }, [search])

  useEffect(() => {
    api.getCategories().then(res => setCategories(res.items)).catch(() => {})
  }, [])

  const handleDelete = async (id: number) => {
    try {
      await api.deleteQuestion(id)
      message.success('删除成功')
      setSelectedIds(prev => { const n = new Set(prev); n.delete(id); return n })
      load()
    } catch (err: any) {
      message.error(err.message || '删除失败')
    }
  }

  const handleEdit = (q: Question) => {
    setEditingQuestion(q)
    editForm.setFieldsValue({
      type: q.type,
      category: q.category,
      stem: q.stem,
      options: q.options?.join('\n') || '',
      answer: q.answer,
      explanation: q.explanation,
    })
    setEditModalOpen(true)
  }

  const handleSaveEdit = async () => {
    if (!editingQuestion) return
    try {
      const values = await editForm.validateFields()
      setSaving(true)
      const data: any = {
        type: values.type,
        category: values.category,
        stem: values.stem,
        answer: values.answer,
        explanation: values.explanation || '',
      }
      if (values.options) {
        data.options = values.options.split('\n').filter((s: string) => s.trim())
      } else {
        data.options = []
      }
      await api.updateQuestion(editingQuestion.id, data)
      message.success('修改成功')
      setEditModalOpen(false)
      load()
    } catch (err: any) {
      if (err.errorFields) return
      message.error(err.message || '修改失败')
    } finally {
      setSaving(false)
    }
  }

  const handleToggleWrong = async (id: number) => {
    try {
      await api.toggleWrong(id)
      message.success('错题标记已更新')
      load()
    } catch (err: any) {
      message.error(err.message || '操作失败')
    }
  }

  const toggleSelect = (id: number) => {
    setSelectedIds(prev => {
      const n = new Set(prev)
      if (n.has(id)) n.delete(id); else n.add(id)
      return n
    })
  }

  const toggleSelectAll = () => {
    if (selectedIds.size === questions.length) {
      setSelectedIds(new Set())
    } else {
      setSelectedIds(new Set(questions.map(q => q.id)))
    }
  }

  const handleExportByCategory = () => {
    setExportCategory('')
    setExportCategoryOpen(true)
  }

  const confirmExportByCategory = () => {
    if (!exportCategory) {
      message.warning('请选择一个分类')
      return
    }
    setExportCategoryOpen(false)
    api.exportPdf({ category: exportCategory }).catch((e) => message.error(e.message))
  }

  const handleExportSelected = () => {
    if (selectedIds.size === 0) return
    const ids = [...selectedIds].join(',')
    api.exportPdf({ question_ids: ids }).catch((e) => message.error(e.message))
  }

  const allSelected = questions.length > 0 && selectedIds.size === questions.length

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div style={{ padding: 12, paddingBottom: 80 }}>
      <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
        <Input.Search
          placeholder="搜索题干"
          prefix={<SearchOutlined />}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onSearch={() => { setPage(1); load() }}
          style={{ flex: 1 }}
          enterButton
        />
        <Dropdown
          menu={{
            items: [
              {
                key: 'filter',
                icon: <DownloadOutlined />,
                label: '按当前筛选导出',
                onClick: () => api.exportPdf({
                  category: categoryFilter || undefined,
                  type: typeFilter || undefined,
                  search: search || undefined,
                }).catch((e) => message.error(e.message)),
              },
              {
                key: 'category',
                icon: <DownloadOutlined />,
                label: '按分类导出...',
                onClick: handleExportByCategory,
              },
            ],
          }}
          trigger={['click']}
        >
          <Button icon={<DownloadOutlined />}>
            导出
          </Button>
        </Dropdown>
      </div>

      <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
        <Select
          placeholder="分类"
          allowClear
          style={{ flex: 1 }}
          onChange={(v) => { setCategoryFilter(v || ''); setPage(1) }}
        >
          <Select.Option value="">全部分类</Select.Option>
          {[...new Set(questions.map((q) => q.category))].map((c) => (
            <Select.Option key={c} value={c}>{c}</Select.Option>
          ))}
        </Select>
        <Select
          placeholder="题型"
          allowClear
          style={{ flex: 1 }}
          onChange={(v) => { setTypeFilter(v || ''); setPage(1) }}
        >
          <Select.Option value="">全部题型</Select.Option>
          {Object.entries(typeLabels).map(([k, v]) => (
            <Select.Option key={k} value={k}>{v}</Select.Option>
          ))}
        </Select>
      </div>

      {!loading && questions.length > 0 && (
        <div
          onClick={toggleSelectAll}
          style={{
            display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8,
            padding: '6px 4px', cursor: 'pointer', fontSize: 13, color: '#1677ff',
          }}
        >
          <Checkbox checked={allSelected} />
          <span>{allSelected ? '取消全选' : '全选本页'}</span>
          {selectedIds.size > 0 && (
            <span style={{ color: '#999', marginLeft: 8 }}>
              已选 {selectedIds.size} 题
            </span>
          )}
        </div>
      )}

      {loading ? (
        <div style={{ textAlign: 'center', paddingTop: 40, color: '#999' }}>加载中...</div>
      ) : questions.length === 0 ? (
        <Empty description="暂无题目" />
      ) : (
        <div className="card-list">
          {questions.map((item) => (
            <div key={item.id} className="mobile-card" style={{ position: 'relative' }}>
              <div
                onClick={() => toggleSelect(item.id)}
                style={{
                  position: 'absolute', left: 10, top: 12, zIndex: 1,
                  cursor: 'pointer',
                }}
              >
                <Checkbox checked={selectedIds.has(item.id)} />
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8, paddingLeft: 28 }}>
                <span style={{
                  display: 'inline-block', padding: '2px 6px', borderRadius: 4,
                  background: '#e6f4ff', color: '#1677ff', fontSize: 11,
                }}>
                  {typeLabels[item.type] || item.type}
                </span>
                <span style={{
                  display: 'inline-block', padding: '2px 6px', borderRadius: 4,
                  background: '#f5f5f5', color: '#666', fontSize: 11,
                }}>
                  {item.category}
                </span>
                {item.is_wrong && (
                  <span style={{
                    display: 'inline-block', padding: '2px 6px', borderRadius: 4,
                    background: '#fff1f0', color: '#cf1322', fontSize: 11,
                  }}>
                    错题
                  </span>
                )}
                <span style={{
                  display: 'inline-block', padding: '2px 6px', borderRadius: 4,
                  background: item.mastery === 0 ? '#fff2e8' : item.mastery >= 3 ? '#f6ffed' : '#fffbe6',
                  color: item.mastery === 0 ? '#fa541c' : item.mastery >= 3 ? '#52c41a' : '#faad14',
                  fontSize: 11, marginLeft: 'auto',
                }}>
                  {['未掌握', '有点印象', '基本掌握', '完全掌握'][item.mastery]}
                </span>
              </div>

              <div style={{
                fontSize: 14, whiteSpace: 'pre-wrap', lineHeight: 1.5,
                color: '#1a1a1a', marginBottom: 10, paddingLeft: 28,
              }}>
                <span style={{ fontWeight: 500 }}>Q: </span>
                {item.stem}
              </div>

              <div style={{
                fontSize: 12, color: '#52c41a', marginBottom: 10,
                background: '#f6ffed', padding: '6px 10px', borderRadius: 6, marginLeft: 28,
              }}>
                答案: {item.answer}
              </div>

              {item.explanation && (
                <div style={{
                  fontSize: 12, color: '#d48806', marginBottom: 10,
                  background: '#fff7e6', padding: '6px 10px', borderRadius: 6, marginLeft: 28,
                }}>
                  解析: {item.explanation}
                </div>
              )}

              <div style={{ display: 'flex', gap: 8, paddingLeft: 28 }}>
                <Button
                  size="small"
                  icon={<EditOutlined />}
                  onClick={() => handleEdit(item)}
                  style={{ flex: 0.6, borderRadius: 6, fontSize: 12 }}
                >
                  编辑
                </Button>
                <Button
                  size="small"
                  onClick={() => handleToggleWrong(item.id)}
                  style={{ flex: 1, borderRadius: 6, fontSize: 12 }}
                >
                  {item.is_wrong ? '取消错题' : '标记错题'}
                </Button>
                <Button
                  size="small"
                  danger
                  onClick={() => {
                    Modal.confirm({
                      title: '确认删除',
                      content: '确定删除这道题吗？此操作不可撤销。',
                      okText: '删除',
                      okButtonProps: { danger: true },
                      cancelText: '取消',
                      onOk: () => handleDelete(item.id),
                    })
                  }}
                  style={{ flex: 0.6, borderRadius: 6, fontSize: 12 }}
                >
                  删除
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <div style={{
          display: 'flex', justifyContent: 'center', alignItems: 'center',
          gap: 12, marginTop: 16, padding: '8px 0',
        }}>
          <Button
            size="small"
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
            icon={<LeftOutlined />}
          >
            上一页
          </Button>
          <span style={{ fontSize: 13, color: '#666' }}>
            {page} / {totalPages}
          </span>
          <Button
            size="small"
            disabled={page >= totalPages}
            onClick={() => setPage(page + 1)}
          >
            <RightOutlined /> 下一页
          </Button>
        </div>
      )}

      {selectedIds.size > 0 && (
        <div style={{
          position: 'fixed', bottom: 56, left: 12, right: 12, zIndex: 100,
          background: '#1677ff', borderRadius: 10, padding: '8px 12px',
          display: 'flex', alignItems: 'center', gap: 8, boxShadow: '0 4px 16px rgba(22,119,255,0.3)',
        }}>
          <span style={{ color: '#fff', fontSize: 13, flex: 1 }}>
            已选择 {selectedIds.size} 道题目
          </span>
          <Button
            size="small"
            ghost
            onClick={() => setSelectedIds(new Set())}
            style={{ color: '#fff', borderColor: 'rgba(255,255,255,0.5)' }}
          >
            取消
          </Button>
          <Button
            size="small"
            type="primary"
            ghost
            icon={<DownloadOutlined />}
            onClick={handleExportSelected}
            style={{ color: '#fff', borderColor: '#fff' }}
          >
            导出选中
          </Button>
        </div>
      )}

      <Modal
        title="编辑题目"
        open={editModalOpen}
        onOk={handleSaveEdit}
        onCancel={() => setEditModalOpen(false)}
        confirmLoading={saving}
        okText="保存"
        cancelText="取消"
        width={480}
      >
        <Form form={editForm} layout="vertical">
          <Form.Item name="type" label="题型" rules={[{ required: true }]}>
            <Select>
              <Select.Option value="single">单选</Select.Option>
              <Select.Option value="multiple">多选</Select.Option>
              <Select.Option value="judge">判断</Select.Option>
              <Select.Option value="fill">填空</Select.Option>
              <Select.Option value="essay">简答</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="category" label="分类" rules={[{ required: true }]}>
            <Input placeholder="请输入分类名称" />
          </Form.Item>
          <Form.Item name="stem" label="题干" rules={[{ required: true, message: '请输入题干' }]}>
            <Input.TextArea rows={3} placeholder="请输入题干内容" />
          </Form.Item>
          <Form.Item name="options" label="选项">
            <Input.TextArea rows={4} placeholder="每行一个选项&#10;例如:&#10;A. 选项一&#10;B. 选项二" />
          </Form.Item>
          <Form.Item name="answer" label="答案" rules={[{ required: true, message: '请输入答案' }]}>
            <Input placeholder="正确答案" />
          </Form.Item>
          <Form.Item name="explanation" label="解析">
            <Input.TextArea rows={3} placeholder="题目解析（可选）" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="按分类导出"
        open={exportCategoryOpen}
        onOk={confirmExportByCategory}
        onCancel={() => setExportCategoryOpen(false)}
        okText="导出"
        cancelText="取消"
      >
        <div style={{ padding: '12px 0' }}>
          <div style={{ fontSize: 13, color: '#666', marginBottom: 8 }}>选择要导出的分类：</div>
          <Select
            placeholder="请选择分类"
            value={exportCategory || undefined}
            onChange={(v) => setExportCategory(v)}
            style={{ width: '100%' }}
          >
            {categories.map((c) => (
              <Select.Option key={c.name} value={c.name}>{c.name}</Select.Option>
            ))}
          </Select>
        </div>
      </Modal>
    </div>
  )
}