import { useState, useCallback, useRef, useEffect } from 'react'
import { Modal, Button } from 'antd'
import ReactCrop, { Crop, PixelCrop, makeAspectCrop, centerCrop, convertToPixelCrop } from 'react-image-crop'
import 'react-image-crop/dist/ReactCrop.css'

interface ImageCropperProps {
  imageUrl: string
  open: boolean
  onCancel: () => void
  onCropComplete: (croppedBlob: Blob) => void
  onSkipCrop: () => void
}

const ASPECT_RATIOS: { label: string; value: number | undefined }[] = [
  { label: '自由', value: undefined },
  { label: '1:1', value: 1 },
  { label: '3:4', value: 3 / 4 },
  { label: '4:3', value: 4 / 3 },
  { label: '16:9', value: 16 / 9 },
]

export default function ImageCropper({ imageUrl, open, onCancel, onCropComplete, onSkipCrop }: ImageCropperProps) {
  const [crop, setCrop] = useState<Crop>()
  const [aspectIndex, setAspectIndex] = useState(0)
  const [completedCrop, setCompletedCrop] = useState<PixelCrop | null>(null)
  const imgRef = useRef<HTMLImageElement>(null)
  const [imgSize, setImgSize] = useState({ width: 0, height: 0 })

  const aspect = ASPECT_RATIOS[aspectIndex].value

  useEffect(() => {
    if (imgSize.width > 0 && imgSize.height > 0 && !crop) {
      const initialCrop = makeAspectCrop(
        { unit: '%', width: 80 },
        aspect ?? imgSize.width / imgSize.height,
        imgSize.width,
        imgSize.height,
      )
      const centered = centerCrop(initialCrop, imgSize.width, imgSize.height)
      setCrop(centered)
      const pixelCrop = convertToPixelCrop(centered, imgSize.width, imgSize.height)
      setCompletedCrop(pixelCrop)
    }
  }, [imgSize])

  const onImageLoad = useCallback((e: React.SyntheticEvent<HTMLImageElement>) => {
    const { width, height } = e.currentTarget
    if (width > 0 && height > 0) {
      setImgSize({ width, height })
    }
  }, [])

  const handleCrop = useCallback(async () => {
    if (!completedCrop || !imgRef.current) return

    const image = imgRef.current
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')!

    const scaleX = image.naturalWidth / image.width
    const scaleY = image.naturalHeight / image.height

    canvas.width = completedCrop.width * scaleX
    canvas.height = completedCrop.height * scaleY

    ctx.drawImage(
      image,
      completedCrop.x * scaleX,
      completedCrop.y * scaleY,
      completedCrop.width * scaleX,
      completedCrop.height * scaleY,
      0, 0,
      completedCrop.width * scaleX,
      completedCrop.height * scaleY,
    )

    canvas.toBlob(
      (blob) => {
        if (blob) onCropComplete(blob)
      },
      'image/jpeg',
      0.9,
    )
  }, [completedCrop, onCropComplete])

  return (
    <Modal
      open={open}
      onCancel={onCancel}
      title="裁剪图片"
      width="100%"
      style={{ top: 0, maxWidth: 500 }}
      footer={
        <div style={{ display: 'flex', gap: 8 }}>
          <Button onClick={onCancel} style={{ flex: 1 }}>取消</Button>
          <Button onClick={onSkipCrop} style={{ flex: 1 }}>不裁剪</Button>
          <Button type="primary" onClick={handleCrop} style={{ flex: 1 }} disabled={!completedCrop}>
            裁剪
          </Button>
        </div>
      }
      destroyOnClose
    >
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: 400,
          background: '#f0f0f0',
          borderRadius: 8,
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <ReactCrop
          crop={crop}
          onChange={(c) => setCrop(c)}
          onComplete={(c) => setCompletedCrop(c)}
          aspect={aspect}
          minWidth={10}
          minHeight={10}
        >
          <img
            ref={imgRef}
            src={imageUrl}
            onLoad={onImageLoad}
            style={{ maxWidth: '100%', maxHeight: 400 }}
          />
        </ReactCrop>
      </div>
      <div style={{ padding: '12px 0 0' }}>
        <div style={{ display: 'flex', justifyContent: 'center', gap: 6 }}>
          {ASPECT_RATIOS.map((item, idx) => (
            <Button
              key={item.label}
              size="small"
              type={aspectIndex === idx ? 'primary' : 'default'}
              onClick={() => setAspectIndex(idx)}
              style={{ minWidth: 44 }}
            >
              {item.label}
            </Button>
          ))}
        </div>
        <div style={{ marginTop: 8, textAlign: 'center', fontSize: 12, color: '#999' }}>
          拖动边角自由调整选区范围
        </div>
      </div>
    </Modal>
  )
}