import { useState, useCallback, useEffect } from 'react'
import { Modal, Slider, Button } from 'antd'
import Cropper, { Area } from 'react-easy-crop'

interface ImageCropperProps {
  imageUrl: string
  open: boolean
  onCancel: () => void
  onCropComplete: (croppedBlob: Blob) => void
  onSkipCrop: () => void
}

interface AspectRatioOption {
  label: string
  value: number | undefined
}

const aspectRatios: AspectRatioOption[] = [
  { label: '自由', value: undefined },
  { label: '1:1', value: 1 / 1 },
  { label: '3:4', value: 3 / 4 },
  { label: '4:3', value: 4 / 3 },
  { label: '16:9', value: 16 / 9 },
]

export default function ImageCropper({ imageUrl, open, onCancel, onCropComplete, onSkipCrop }: ImageCropperProps) {
  const [crop, setCrop] = useState({ x: 0, y: 0 })
  const [zoom, setZoom] = useState(1)
  const [aspectIndex, setAspectIndex] = useState(0)
  const [croppedAreaPixels, setCroppedAreaPixels] = useState<Area | null>(null)
  const [naturalAspect, setNaturalAspect] = useState(4 / 3)

  useEffect(() => {
    if (open && imageUrl) {
      const img = new Image()
      img.onload = () => {
        setNaturalAspect(img.naturalWidth / img.naturalHeight)
      }
      img.src = imageUrl
    }
  }, [open, imageUrl])

  const aspect = aspectRatios[aspectIndex].value ?? naturalAspect

  const onCropChange = useCallback((location: { x: number; y: number }) => {
    setCrop(location)
  }, [])

  const onZoomChange = useCallback((zoom: number) => {
    setZoom(zoom)
  }, [])

  const onCropAreaComplete = useCallback((_: Area, croppedAreaPixels: Area) => {
    setCroppedAreaPixels(croppedAreaPixels)
  }, [])

  const handleCrop = useCallback(async () => {
    if (!croppedAreaPixels) return

    const image = new Image()
    image.crossOrigin = 'anonymous'
    image.src = imageUrl
    await new Promise((resolve) => { image.onload = resolve })

    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')!
    canvas.width = croppedAreaPixels.width
    canvas.height = croppedAreaPixels.height

    ctx.drawImage(
      image,
      croppedAreaPixels.x, croppedAreaPixels.y,
      croppedAreaPixels.width, croppedAreaPixels.height,
      0, 0,
      croppedAreaPixels.width, croppedAreaPixels.height,
    )

    canvas.toBlob(
      (blob) => {
        if (blob) onCropComplete(blob)
      },
      'image/jpeg',
      0.9,
    )
  }, [croppedAreaPixels, onCropComplete, imageUrl])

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
          <Button type="primary" onClick={handleCrop} style={{ flex: 1 }} disabled={!croppedAreaPixels}>
            裁剪
          </Button>
        </div>
      }
      destroyOnClose
    >
      <div style={{ position: 'relative', width: '100%', height: 400, background: '#f0f0f0', borderRadius: 8, overflow: 'hidden' }}>
        <Cropper
          image={imageUrl}
          crop={crop}
          zoom={zoom}
          aspect={aspect}
          onCropChange={onCropChange}
          onZoomChange={onZoomChange}
          onCropComplete={onCropAreaComplete}
        />
      </div>
      <div style={{ padding: '12px 0 0' }}>
        <div style={{ display: 'flex', justifyContent: 'center', gap: 6, marginBottom: 12 }}>
          {aspectRatios.map((item, idx) => (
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
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontSize: 12, color: '#999' }}>缩放</span>
          <Slider
            min={1}
            max={3}
            step={0.1}
            value={zoom}
            onChange={onZoomChange}
            style={{ flex: 1 }}
          />
        </div>
      </div>
    </Modal>
  )
}
