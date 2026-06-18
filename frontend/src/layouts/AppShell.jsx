import { BarChart3, FileText, Home, LogOut, Sparkles, UserRound } from "lucide-react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

const nav = [
  { to: "/app", label: "Dashboard", icon: Home },
  { to: "/app/interview", label: "Mock Interview", icon: Sparkles },
  { to: "/app/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/app/resume", label: "Resume & ATS", icon: FileText },
  { to: "/app/profile", label: "Profile Settings", icon: UserRound },
];

export default function AppShell() {
  const { logout, user } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    toast.info("Signed out successfully");
    navigate("/");
  }

  return (
    <div className="cinema-bg">
      <div className="mx-auto flex min-h-screen max-w-[1440px] flex-col lg:flex-row">
        {/* Sidebar */}
        <aside className="border-white/[0.04] bg-slate-950/40 p-6 backdrop-blur-xl lg:sticky lg:top-0 lg:h-screen lg:w-72 lg:border-r flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between">
              <Logo />
            </div>
            
            <nav className="mt-8 grid gap-1">
              {nav.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/app"}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-xs font-medium transition-all ${
                      isActive
                        ? "bg-white/[0.04] border border-white/[0.04] text-white shadow-sm font-semibold"
                        : "text-slate-400 border border-transparent hover:text-slate-200 hover:bg-white/[0.02]"
                    }`
                  }
                >
                  <item.icon size={15} className="shrink-0" />
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </div>

          <div className="space-y-4">
            {/* User Profile Info */}
            <div className="rounded-xl border border-white/[0.04] bg-slate-950/60 p-4">
              <div className="flex items-center gap-3">
                <div className="h-8 w-8 rounded-lg bg-slate-800 border border-white/5 flex items-center justify-center font-bold text-xs text-slate-100">
                  {user?.name?.slice(0, 2).toUpperCase() || "US"}
                </div>
                <div className="overflow-hidden">
                  <p className="text-xs font-semibold text-slate-100 truncate">{user?.name}</p>
                  <p className="text-[10px] text-slate-500 truncate mt-0.5">{user?.target_role || "Candidate"}</p>
                </div>
              </div>
            </div>

            {/* Logout button */}
            <Button
              variant="ghost"
              className="w-full justify-start text-[11px] py-2 h-9 text-slate-400 hover:text-white border-white/[0.04] hover:bg-white/[0.04]"
              onClick={handleLogout}
            >
              <LogOut size={13} />
              Sign Out
            </Button>
          </div>
        </aside>

        {/* Content Area */}
        <main className="flex-1 p-6 sm:p-8 lg:p-12 overflow-x-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
