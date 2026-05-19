import { Card, Button, Select, Input, Space, Modal } from 'antd'
import { DeleteOutlined, PlusOutlined } from '@ant-design/icons'

interface QuestionFormData {
  type: string
  category: string
  stem: string
  options: string[]
  answer: string
  explanation: string
}

interface QuestionCardListProps {
  questions: QuestionFormData[]
  onChange: (index: number, field: string, value: any) => void
  onRemove: (index: number) => void
  onAdd: () => void
}

export default function QuestionCardList({ questions, onChange, onRemove, onAdd }: QuestionCardListProps) {
  return (
    <div>
      <div className="mobile-card" style={{ marginBottom: 12 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
          <span style={{ fontSize: 15, fontWeight: 600 }}>已识别题目</span>
          <Button type="primary" size="small" icon={<PlusOutlined />} onClick={onAdd}>
            添加题目
          </Button>
        </div>
        {questions.length === 0 ? (
          <div style={{ color: '#999', textAlign: 'center', padding: '20px 0' }}>
            暂无题目，请上传图片进行识别
          </div>
        ) : (
          questions.map((q, index) => (
            <Card
              key={index}
              size="small"
              style={{ marginBottom: 12 }}
              title={`题目 ${index + 1}`}
              extra={
                questions.length > 1 && (
                  <DeleteOutlined
                    onClick={() => {
                      Modal.confirm({
                        title: '确认删除',
                        content: `确定删除「题目 ${index + 1}」吗？此操作不可撤销。`,
                        okText: '删除',
                        okButtonProps: { danger: true },
                        cancelText: '取消',
                        onOk: () => onRemove(index),
                      })
                    }}
                    style={{ color: '#ff4d4f' }}
                  />
                )
              }
            >
              <Space direction="vertical" style={{ width: '100%' }} size="small">
                <div style={{ display: 'flex', gap: 8 }}>
                  <Select
                    value={q.type}
                    onChange={(v) => onChange(index, 'type', v)}
                    style={{ width: 100 }}
                    size="small"
                  >
                    <Select.Option value="single">单选题</Select.Option>
                    <Select.Option value="multiple">多选题</Select.Option>
                    <Select.Option value="judge">判断题</Select.Option>
                    <Select.Option value="fill">填空题</Select.Option>
                    <Select.Option value="essay">简答题</Select.Option>
                  </Select>
                  <Input
                    placeholder="分类"
                    value={q.category}
                    onChange={(e) => onChange(index, 'category', e.target.value)}
                    size="small"
                    style={{ flex: 1 }}
                  />
                </div>
                <Input.TextArea
                  rows={2}
                  placeholder="题干"
                  value={q.stem}
                  onChange={(e) => onChange(index, 'stem', e.target.value)}
                  size="small"
                />
                <Input.TextArea
                  rows={2}
                  placeholder="选项（每行一个，如：A. 选项内容）"
                  value={q.options?.join('\n') || ''}
                  onChange={(e) => onChange(index, 'options', e.target.value.split('\n').filter(o => o.trim()))}
                  size="small"
                />
                <Input
                  placeholder="答案"
                  value={q.answer}
                  onChange={(e) => onChange(index, 'answer', e.target.value)}
                  size="small"
                />
                <Input.TextArea
                  rows={2}
                  placeholder="解析（可选）"
                  value={q.explanation}
                  onChange={(e) => onChange(index, 'explanation', e.target.value)}
                  size="small"
                />
              </Space>
            </Card>
          ))
        )}
      </div>
    </div>
  )
}