import { AnimatePresence, motion } from "framer-motion";
import { CheckCircle2, AlertCircle, Info, X } from "lucide-react";
import { createContext, useContext, useState, useCallback, useMemo } from "react";

const ToastContext = createContext(null);

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);

  const show = useCallback((message, type = "info", duration = 4000) => {
    const id = Math.random().toString(36).substring(2, 9);
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, duration);
  }, []);

  const success = useCallback((message) => show(message, "success"), [show]);
  const error = useCallback((message) => show(message, "error"), [show]);
  const info = useCallback((message) => show(message, "info"), [show]);

  const remove = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const value = useMemo(() => ({ success, error, info, remove }), [success, error, info, remove]);

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="fixed right-6 top-6 z-[9999] flex flex-col gap-3 w-full max-w-sm pointer-events-none">
        <AnimatePresence>
          {toasts.map((toast) => (
            <motion.div
              key={toast.id}
              initial={{ opacity: 0, y: -20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -10, scale: 0.95 }}
              className="pointer-events-auto flex items-start gap-3 rounded-xl border border-white/5 bg-slate-950/90 p-4 shadow-premium backdrop-blur-md"
            >
              {toast.type === "success" && <CheckCircle2 className="text-accent-emerald shrink-0 mt-0.5" size={18} />}
              {toast.type === "error" && <AlertCircle className="text-accent-rose shrink-0 mt-0.5" size={18} />}
              {toast.type === "info" && <Info className="text-accent-sky shrink-0 mt-0.5" size={18} />}
              
              <div className="flex-1 text-xs font-medium text-slate-200 leading-5">
                {toast.message}
              </div>

              <button
                onClick={() => remove(toast.id)}
                className="text-slate-500 hover:text-slate-300 transition shrink-0"
              >
                <X size={14} />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error("useToast must be used within a ToastProvider");
  }
  return context;
}
