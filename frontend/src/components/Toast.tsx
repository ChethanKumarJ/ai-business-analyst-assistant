import { createContext, useCallback, useContext, useState, type ReactNode } from 'react';

export interface ToastItem { id: number; kind: 'success' | 'error'; message: string }
const ToastContext = createContext<(kind: ToastItem['kind'], message: string) => void>(() => {});
export const useToast = () => useContext(ToastContext);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);
  const push = useCallback((kind: ToastItem['kind'], message: string) => {
    const id = Date.now() + Math.random();
    setToasts((t) => [...t.slice(-3), { id, kind, message }]);
    window.setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4500);
  }, []);
  return (
    <ToastContext.Provider value={push}>
      {children}
      <div aria-live="polite" className="pointer-events-none fixed bottom-4 right-4 z-50 flex w-80 max-w-[calc(100vw-2rem)] flex-col gap-2">
        {toasts.map((t) => (
          <p key={t.id} role={t.kind === 'error' ? 'alert' : 'status'}
            className={`toast-in pointer-events-auto rounded-xl px-4 py-3 text-sm font-medium shadow-lg ${t.kind === 'success' ? 'bg-emerald-700 text-white' : 'bg-red-700 text-white'}`}>
            {t.message}
          </p>
        ))}
      </div>
    </ToastContext.Provider>
  );
}
