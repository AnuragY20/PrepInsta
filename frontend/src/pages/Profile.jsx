import { Save } from "lucide-react";
import { useEffect, useState } from "react";
import { api, getErrorMessage } from "../api/client.js";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function Profile() {
  const { setUser } = useAuth();
  const toast = useToast();
  const [form, setForm] = useState({ name: "", role: "", target_role: "", bio: "", location: "", website: "" });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get("/profile").then(({ data }) => setForm({
      name: data.name || "",
      role: data.role || "",
      target_role: data.target_role || "",
      bio: data.bio || "",
      location: data.location || "",
      website: data.website || "",
    })).catch(() => {});
  }, []);

  async function save(event) {
    event.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.put("/profile", form);
      setUser(data);
      toast.success("Profile saved successfully!");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header section */}
      <div className="border-b border-white/[0.04] pb-6">
        <p className="section-label">Settings</p>
        <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-white lg:text-4xl">
          Candidate Profile
        </h1>
        <p className="mt-2 text-sm text-slate-400 max-w-xl font-medium leading-6">
          Update your candidate profile keywords to calibrate the AI mock interview difficulty.
        </p>
      </div>

      <Card className="max-w-3xl p-6">
        <form onSubmit={save} className="grid gap-5">
          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Candidate Name</label>
              <input className="field mt-1.5 h-10 text-xs" placeholder="Jane Doe" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
            </div>
            
            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Location</label>
              <input className="field mt-1.5 h-10 text-xs" placeholder="San Francisco, CA" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} />
            </div>

            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Current Role</label>
              <input className="field mt-1.5 h-10 text-xs" placeholder="Software Engineer" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} />
            </div>
            
            <div>
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Target Job Role</label>
              <input className="field mt-1.5 h-10 text-xs" placeholder="Senior AI Product Engineer" value={form.target_role} onChange={(e) => setForm({ ...form, target_role: e.target.value })} />
            </div>
          </div>

          <div>
            <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Website URL</label>
            <input className="field mt-1.5 h-10 text-xs" placeholder="https://portfolio.dev" value={form.website} onChange={(e) => setForm({ ...form, website: e.target.value })} />
          </div>

          <div>
            <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Professional Bio</label>
            <textarea className="field mt-1.5 min-h-32 text-xs leading-5 p-4 resize-none" placeholder="Write a brief professional summary..." value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} />
          </div>

          <Button className="h-10 text-xs font-semibold px-6 bg-slate-100 hover:bg-white text-slate-950 w-fit" disabled={loading}>
            <Save size={13} /> {loading ? "Saving Changes..." : "Save Settings"}
          </Button>
        </form>
      </Card>
    </div>
  );
}
