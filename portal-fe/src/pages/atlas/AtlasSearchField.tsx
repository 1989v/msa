import { useEffect, useId, useRef, useState, type ReactNode } from 'react';

export interface AtlasSearchOption {
  id: string;
  content: ReactNode;
}

/** 두 검색창의 키보드·터치 선택과 포커스 동작을 함께 유지한다. */
export default function AtlasSearchField({
  query, onQuery, options, onPick, label, placeholder, prefix, className, message, busy = false, shortcut = false,
}: {
  query: string;
  onQuery: (value: string) => void;
  options: AtlasSearchOption[];
  onPick: (id: string) => void;
  label: string;
  placeholder: string;
  prefix?: ReactNode;
  className: string;
  message?: string;
  busy?: boolean;
  shortcut?: boolean;
}) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const composing = useRef(false);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const shown = open && !!query.trim();
  const available = shown && !busy ? options : [];
  const current = active >= 0 && active < available.length ? active : -1;
  useEffect(() => {
    if (!shortcut) return;
    const focusSearch = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (event.key !== '/' || event.defaultPrevented || event.isComposing || event.ctrlKey || event.metaKey || event.altKey
        || target?.closest('input, textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"], [role="combobox"]')) return;
      event.preventDefault();
      input.current?.focus();
    };
    document.addEventListener('keydown', focusSearch);
    return () => document.removeEventListener('keydown', focusSearch);
  }, [shortcut]);
  const pick = (conceptId: string) => {
    setOpen(false);
    onQuery('');
    input.current?.blur();
    onPick(conceptId);
  };

  return (
    <div
      className={className}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setOpen(false);
      }}
    >
      <label className={`${className.startsWith('atlas-jump') ? 'atlas-jump' : 'atlas-search'}__field`}>
        {prefix}
        <input
          ref={input}
          type="search"
          role="combobox"
          value={query}
          aria-label={label}
          placeholder={placeholder}
          autoComplete="off"
          aria-autocomplete="list"
          aria-expanded={shown}
          aria-controls={shown && available.length ? `${id}-list` : undefined}
          aria-activedescendant={current >= 0 ? `${id}-option-${current}` : undefined}
          aria-keyshortcuts={shortcut ? '/' : undefined}
          aria-busy={busy}
          onFocus={() => setOpen(true)}
          onChange={(event) => {
            onQuery(event.target.value);
            setOpen(true);
            setActive(-1);
          }}
          onCompositionStart={() => { composing.current = true; }}
          onCompositionEnd={() => { composing.current = false; }}
          onKeyDown={(event) => {
            if (composing.current || event.nativeEvent.isComposing || event.keyCode === 229) return;
            if (event.key === 'Escape') {
              event.preventDefault();
              event.stopPropagation();
              setOpen(false);
              setActive(-1);
              return;
            }
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
              event.preventDefault();
              setOpen(true);
              if (options.length && !busy) {
                const delta = event.key === 'ArrowDown' ? 1 : -1;
                const next = !shown || current < 0 ? (delta === 1 ? 0 : options.length - 1) : (current + delta + options.length) % options.length;
                setActive(next);
                document.getElementById(`${id}-option-${next}`)?.scrollIntoView?.({ block: 'nearest' });
              }
            } else if ((event.key === 'Home' || event.key === 'End') && available.length) {
              event.preventDefault();
              const next = event.key === 'Home' ? 0 : available.length - 1;
              setActive(next);
              document.getElementById(`${id}-option-${next}`)?.scrollIntoView?.({ block: 'nearest' });
            } else if (event.key === 'Enter' && available.length) {
              event.preventDefault();
              pick(available[current < 0 ? 0 : current].id);
            }
          }}
        />
      </label>
      {shown && available.length > 0 && (
        <ul id={`${id}-list`} role="listbox" aria-label="개념 후보" className={`${className.startsWith('atlas-jump') ? 'atlas-jump' : 'atlas-search'}__list`}>
          {available.map((option, index) => (
            <li key={option.id} role="presentation">
              <button
                id={`${id}-option-${index}`}
                type="button"
                role="option"
                aria-selected={index === current}
                tabIndex={-1}
                onMouseDown={(event) => event.preventDefault()}
                onClick={() => pick(option.id)}
              >
                {option.content}
              </button>
            </li>
          ))}
        </ul>
      )}
      {shown && message && <p role="status" className="atlas-search__feedback">{message}</p>}
    </div>
  );
}
