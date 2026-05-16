import { useState } from 'react'
import { Upload, Button, Card, Space, Tag, App } from 'antd'
import { InboxOutlined, FileWordOutlined, FileExcelOutlined, FilePdfOutlined } from '@ant-design/icons'
import * as api from '../services/api'
import type { ImportResult } from '../types'

type ImportType = 'docx' | 'xlsx' | 'pdf'

const typeConfig: Record<ImportType, { accept: string; icon: React.ReactNode; label: string }> = {
  docx: { accept: '.docx,.doc', icon: <FileWordOutlined />, label: 'Word 文档' },
  xlsx: { accept: '.xlsx,.xls', icon: <FileExcelOutlined />, label: 'Excel 表格' },
  pdf: { accept: '.pdf', icon: <FilePdfOutlined />, label: 'PDF 文件' },
}

export default function ImportPage() {
  const { message } = App.useApp()
  const [importType, setImportType] = useState<ImportType>('docx')
  const [loading, setLoading] = useState(false)
  const [importResult, setImportResult] = useState<ImportResult | null>(null)
  const [saving, setSaving] = useState(false)
  const [savedCount, setSavedCount] = useState(0)

  const handleImport = async (file: File) => {
    setLoading(true)
    setImportResult(null)
    setSavedCount(0)
    try {
      let result: ImportResult
      if (importType === 'docx') result = await api.importDocx(file)
      else if (importType === 'xlsx') result = await api.importXlsx(file)
      else result = await api.importPdf(file)
      setImportResult(result)
      if (result.count === 0) {
        message.warning('未识别到任何题目，请检查文件格式')
      } else {
        message.success(`成功识别 ${result.count} 道题目`)
      }
    } catch (e: any) {
      message.error(e.message || '导入失败')
    } finally {
      setLoading(false)
    }
    return false
  }

  const handleSaveAll = async () => {
    if (!importResult?.items.length) return
    setSaving(true)
    let count = 0
    for (const q of importResult.items) {
      try {
        await api.createQuestion(q)
        count++
        setSavedCount(count)
      } catch {
        /* skip */
      }
    }
    setSaving(false)
    message.success(`成功保存 ${count}/${importResult.items.length} 道题目到题库`)
    if (count === importResult.items.length) {
      setImportResult(null)
    }
  }

  return (
    <div style={{ padding: 12, paddingBottom: 64 }}>
      <div className="mobile-card" style={{ marginBottom: 16 }}>
        <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>选择导入格式</div>
        <Space>
          {(Object.entries(typeConfig) as [ImportType, typeof typeConfig['docx']][]).map(([key, cfg]) => (
            <Button
              key={key}
              type={importType === key ? 'primary' : 'default'}
              icon={cfg.icon}
              onClick={() => setImportType(key)}
            >
              {cfg.label}
            </Button>
          ))}
        </Space>
      </div>

      <div className="mobile-card" style={{ marginBottom: 16 }}>
        <Upload.Dragger
          accept={typeConfig[importType].accept}
          beforeUpload={handleImport}
          showUploadList={false}
          disabled={loading}
        >
          <p className="ant-upload-drag-icon">
            {typeConfig[importType].icon}
          </p>
          <p className="ant-upload-text">
            {loading ? '正在识别...' : `点击或拖拽 ${typeConfig[importType].label} 文件到此区域`}
          </p>
          <p className="ant-upload-hint">
            支持批量导入多道题目，文件中的题目将自动解析
          </p>
        </Upload.Dragger>
      </div>

      {importResult && (
        <div className="mobile-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <span style={{ fontSize: 15, fontWeight: 600 }}>
              识别结果（共 {importResult.count} 题）
            </span>
            <Button type="primary" loading={saving} onClick={handleSaveAll} size="small">
              {saving ? `保存中 ${savedCount}/${importResult.count}` : '全部保存到题库'}
            </Button>
          </div>
          {importResult.items.map((q, idx) => (
            <Card
              key={idx}
              size="small"
              style={{ marginBottom: 8 }}
              title={
                <Space>
                  <Tag color="blue">第 {idx + 1} 题</Tag>
                  <Tag>{q.type === 'single' ? '单选' : '填空'}</Tag>
                  {q.category && <span style={{ fontSize: 12, color: '#999' }}>{q.category}</span>}
                </Space>
              }
            >
              <div style={{ marginBottom: 4 }}><strong>题干：</strong>{q.stem}</div>
              {q.options && q.options.length > 0 && (
                <div style={{ marginBottom: 4 }}><strong>选项：</strong>{q.options.join(' | ')}</div>
              )}
              {q.answer && <div style={{ marginBottom: 4 }}><strong>答案：</strong>{q.answer}</div>}
              {q.explanation && <div><strong>解析：</strong>{q.explanation}</div>}
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}