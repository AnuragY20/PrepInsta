export default function Card({ className = "", children }) {
  return <div className={`glass-panel rounded-xl p-6 ${className}`}>{children}</div>;
}
