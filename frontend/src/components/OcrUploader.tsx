import { useState, useEffect } from 'react'
import { Upload, Progress, Switch } from 'antd'
import { CameraOutlined } from '@ant-design/icons'
import ImageCropper from './ImageCropper'
import type { OcrResult } from '../types'

interface OcrUploaderProps {
  multiMode: boolean
  onMultiModeChange: (multi: boolean) => void
  onOcrComplete: (result: OcrResult) => void
  onOcrStart: (file: File) => void
  loading: boolean
  progress: number
  resetKey?: number
}

export default function OcrUploader({
  multiMode,
  onMultiModeChange,
  onOcrStart,
  loading,
  progress,
  resetKey,
}: OcrUploaderProps) {
  const [fileList, setFileList] = useState<any[]>([])
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [imageUrl, setImageUrl] = useState<string>('')
  const [cropOpen, setCropOpen] = useState(false)

  useEffect(() => {
    setFileList([])
    setSelectedFile(null)
    setImageUrl('')
  }, [resetKey])

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
    const url = URL.createObjectURL(file)
    setImageUrl(url)
    setCropOpen(true)
    return false
  }

  const handleCropComplete = async (croppedBlob: Blob) => {
    setCropOpen(false)
    setImageUrl('')
    const croppedFile = new File([croppedBlob], selectedFile?.name || 'image.jpg', { type: 'image/jpeg' })
    onOcrStart(croppedFile)
    setSelectedFile(null)
  }

  const handleSkipCrop = () => {
    setCropOpen(false)
    if (selectedFile) {
      onOcrStart(selectedFile)
      setSelectedFile(null)
      setImageUrl('')
    }
  }

  return (
    <div className="mobile-card" style={{ marginBottom: 12 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ fontSize: 15, fontWeight: 600 }}>图片上传 / OCR 识别</div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 13 }}>单题</span>
          <Switch size="small" checked={multiMode} onChange={onMultiModeChange} />
          <span style={{ fontSize: 13 }}>多题</span>
        </div>
      </div>

      <Upload.Dragger
        accept="image/*"
        fileList={fileList}
        beforeUpload={handleFileSelect}
        onChange={(info) => setFileList(info.fileList)}
        style={{ borderRadius: 12 }}
        disabled={loading}
      >
        <CameraOutlined style={{ fontSize: 36, color: '#1677ff' }} />
        <p style={{ fontSize: 14, marginTop: 8 }}>点击或拖拽图片上传</p>
        <p style={{ fontSize: 12, color: '#999' }}>支持 JPG / PNG / WebP 格式</p>
      </Upload.Dragger>

      {loading && <Progress percent={progress} />}

      <ImageCropper
        imageUrl={imageUrl}
        open={cropOpen}
        onCancel={() => { setCropOpen(false); setImageUrl(''); setSelectedFile(null) }}
        onCropComplete={handleCropComplete}
        onSkipCrop={handleSkipCrop}
      />

      {multiMode && (
        <div style={{ marginTop: 8, fontSize: 12, color: '#666' }}>
          开启多题模式可一次识别图片中的多道题目
        </div>
      )}
    </div>
  )
}
