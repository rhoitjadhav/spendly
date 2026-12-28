import { useEffect, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'

export const HEADER_SLOT_ID = 'header-slot'

// Renders children into the Layout header so a page can put its own controls there.
export default function HeaderSlot({ children }: { children: ReactNode }) {
  const [el, setEl] = useState<HTMLElement | null>(null)
  useEffect(() => setEl(document.getElementById(HEADER_SLOT_ID)), [])
  return el ? createPortal(children, el) : null
}
