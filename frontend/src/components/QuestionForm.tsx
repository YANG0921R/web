import { Form, Input, Button, Select, Table } from 'antd'
import type { FormInstance } from 'antd'

interface QuestionFormProps {
  form: FormInstance
  detectedTables: string[][][]
  onSave: () => void
  saving: boolean
  onValuesChange?: (changedValues: any, allValues: any) => void
}

export default function QuestionForm({ form, detectedTables, onSave, saving, onValuesChange }: QuestionFormProps) {
  return (
    <div className="mobile-card">
      <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>题目信息编辑</div>
      <Form form={form} layout="vertical" size="middle" onValuesChange={onValuesChange}>
        <div style={{ display: 'flex', gap: 8 }}>
          <Form.Item name="type" label="题型" initialValue="single" style={{ flex: 1 }}>
            <Select>
              <Select.Option value="single">单选题</Select.Option>
              <Select.Option value="multiple">多选题</Select.Option>
              <Select.Option value="judge">判断题</Select.Option>
              <Select.Option value="fill">填空题</Select.Option>
              <Select.Option value="essay">简答题</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="category" label="分类" initialValue="未分类" style={{ flex: 1 }}>
            <Input placeholder="输入分类名称" />
          </Form.Item>
        </div>
        <Form.Item name="stem" label="题干" rules={[{ required: true, message: '请输入题干' }]}>
          <Input.TextArea rows={4} placeholder="请输入题目内容" />
        </Form.Item>
        <Form.Item name="options" label="选项">
          <Select mode="tags" placeholder="输入选项后回车添加（如：A. 选项内容）" />
        </Form.Item>
        <Form.Item name="answer" label="答案">
          <Input placeholder="请输入正确答案" />
        </Form.Item>
        <Form.Item name="explanation" label="解析">
          <Input.TextArea rows={3} placeholder="请输入答案解析（可选）" />
        </Form.Item>
        {detectedTables.length > 0 && (
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 13, fontWeight: 500, marginBottom: 8, color: '#1677ff' }}>
              检测到的表格
            </div>
            {detectedTables.map((table, tableIdx) => (
              <Table
                key={tableIdx}
                dataSource={table.slice(1).map((row, rowIdx) => {
                  const obj: any = { key: rowIdx }
                  row.forEach((cell, colIdx) => {
                    obj[`col${colIdx}`] = cell
                  })
                  return obj
                })}
                columns={table[0].map((header, colIdx) => ({
                  title: header || `列${colIdx + 1}`,
                  dataIndex: `col${colIdx}`,
                  key: `col${colIdx}`,
                  width: 120,
                }))}
                pagination={false}
                size="small"
                bordered
                scroll={{ x: 'max-content' }}
                style={{ marginBottom: 12 }}
              />
            ))}
          </div>
        )}
        <Button type="primary" onClick={onSave} loading={saving} block size="large">
          保存题目
        </Button>
      </Form>
    </div>
  )
}