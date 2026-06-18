import { Navigate, Route, Routes } from "react-router-dom";
import AppShell from "./layouts/AppShell.jsx";
import Analytics from "./pages/Analytics.jsx";
import Auth from "./pages/Auth.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Landing from "./pages/Landing.jsx";
import MockInterview from "./pages/MockInterview.jsx";
import Profile from "./pages/Profile.jsx";
import ResumeAnalysis from "./pages/ResumeAnalysis.jsx";
import { useAuth } from "./context/AuthContext.jsx";

function ProtectedRoute({ children }) {
  const { user, booting } = useAuth();
  if (booting) return <div className="grid min-h-screen place-items-center bg-obsidian text-white">Loading PrismPrep...</div>;
  return user ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Auth mode="login" />} />
      <Route path="/register" element={<Auth mode="register" />} />
      <Route
        path="/app"
        element={
          <ProtectedRoute>
            <AppShell />
          </ProtectedRoute>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="interview" element={<MockInterview />} />
        <Route path="analytics" element={<Analytics />} />
        <Route path="resume" element={<ResumeAnalysis />} />
        <Route path="profile" element={<Profile />} />
      </Route>
    </Routes>
  );
}
