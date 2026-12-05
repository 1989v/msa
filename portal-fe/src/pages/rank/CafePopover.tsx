import { useState, type ReactNode } from "react";
import CafeSheet from "./CafeSheet";

/** Anchors can sit at either viewport edge; option panels always use the shared sheet. */
export default function CafePopover({
  label,
  children,
}: {
  label: string;
  children: (close: () => void) => ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);
  return (
    <div className="cafe-popover">
      <button
        type="button"
        aria-haspopup="dialog"
        aria-expanded={open}
        onClick={() => setOpen(true)}
      >
        {label}
        <span aria-hidden="true">⌄</span>
      </button>
      {open && (
        <CafeSheet title={label} close={close}>
          <div className="cafe-popover-sheet">{children(close)}</div>
        </CafeSheet>
      )}
    </div>
  );
}
