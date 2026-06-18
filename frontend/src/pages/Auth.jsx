import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import Logo from "../components/Logo.jsx";
import { getErrorMessage } from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function Auth({ mode }) {
  const isRegister = mode === "register";
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      if (isRegister) {
        await register(form);
        toast.success("Welcome! Account created successfully");
      } else {
        await login({ email: form.email, password: form.password });
        toast.success("Welcome back!");
      }
      navigate("/app");
    } catch (err) {
      const errMsg = getErrorMessage(err);
      setError(errMsg);
      toast.error(errMsg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="cinema-bg grid min-h-screen place-items-center px-5 py-12">
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="w-full max-w-sm space-y-6"
      >
        <div className="flex justify-center">
          <Logo />
        </div>
        
        <Card className="p-8">
          <p className="section-label">{isRegister ? "Start Today" : "Welcome Back"}</p>
          <h1 className="mt-3 text-2xl font-bold tracking-tight text-white">
            {isRegister ? "Create your cockpit." : "Sign in to practice."}
          </h1>
          
          <form onSubmit={submit} className="mt-6 space-y-4">
            {isRegister && (
              <div>
                <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Full Name</label>
                <input className="field mt-1.5 h-10 text-xs" placeholder="Jane Doe" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
              </div>
            )}
            
            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Email Address</label>
              <input className="field mt-1.5 h-10 text-xs" type="email" placeholder="name@domain.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
            </div>

            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Password</label>
              <input className="field mt-1.5 h-10 text-xs" type="password" placeholder="••••••••" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required minLength={8} />
            </div>

            {error ? (
              <p className="rounded-lg border border-accent-rose/10 bg-accent-rose/10 p-3 text-[11px] text-accent-rose font-semibold leading-5">
                {error}
              </p>
            ) : null}

            <Button className="w-full h-10 text-xs font-semibold bg-slate-100 hover:bg-white text-slate-950 shadow-sm mt-2" disabled={loading}>
              {loading ? "Verifying..." : isRegister ? "Create Account" : "Sign In"} <ArrowRight size={13} />
            </Button>
          </form>

          <p className="mt-6 text-center text-xs text-slate-500 font-medium">
            {isRegister ? "Already have an account?" : "New to PrismPrep?"}{" "}
            <Link className="font-semibold text-slate-300 hover:text-white transition" to={isRegister ? "/login" : "/register"}>
              {isRegister ? "Sign in" : "Create one"}
            </Link>
          </p>
        </Card>
      </motion.div>
    </div>
  );
}
