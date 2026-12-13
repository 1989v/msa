import { useEffect, useRef, type ReactNode } from "react";
import { X } from "lucide-react";

/** Shared bottom sheet: labelled dialog, trapped focus, Escape and focus restoration. */
export default function CafeSheet({
  title,
  className = "",
  close,
  children,
}: {
  title: string;
  className?: string;
  close: () => void;
  children: ReactNode;
}) {
  const panel = useRef<HTMLElement>(null);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const frame = requestAnimationFrame(() =>
      panel.current
        ?.querySelector<HTMLElement>("input,button,select,a[href]")
        ?.focus(),
    );
    return () => {
      cancelAnimationFrame(frame);
      document.body.style.overflow = overflow;
      previous?.focus();
    };
  }, []);
  return (
    <div
      className="cafe-sheet-backdrop"
      onClick={(event) => {
        if (event.target === event.currentTarget) close();
      }}
    >
      <section
        className={`cafe-sheet ${className}`}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        ref={panel}
        onKeyDown={(event) => {
          if (event.key === "Escape") {
            event.stopPropagation();
            event.preventDefault();
            close();
          }
          if (event.key === "Tab") {
            const controls = [
              ...(panel.current?.querySelectorAll<HTMLElement>(
                'button:not(:disabled),input:not(:disabled),select:not(:disabled),a[href],summary,[tabindex="0"]',
              ) ?? []),
            ].filter(
              (control) =>
                !control.closest("details:not([open])") ||
                control.matches("summary"),
            );
            const first = controls[0],
              last = controls.at(-1);
            if (event.shiftKey && document.activeElement === first) {
              event.preventDefault();
              last?.focus();
            }
            if (!event.shiftKey && document.activeElement === last) {
              event.preventDefault();
              first?.focus();
            }
          }
        }}
      >
        <header>
          <h2>{title}</h2>
          <button
            className="cafe-icon-button"
            aria-label="닫기"
            onClick={close}
          >
            <X size={22} />
          </button>
        </header>
        {children}
      </section>
    </div>
  );
}
