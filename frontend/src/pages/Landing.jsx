import { motion } from "framer-motion";
import { ArrowRight, Check, Clock3, Loader2, Play, Send, Signal, Users } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, getErrorMessage } from "../api/client.js";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import Logo from "../components/Logo.jsx";
import { companyLogos, features, outcomes, pricing, successMetrics, testimonials } from "../data/landing.js";
import { useToast } from "../context/ToastContext.jsx";

const fade = {
  initial: { opacity: 0, y: 12 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: "-80px" },
  transition: { duration: 0.45, ease: "easeOut" },
};

const initialContact = { name: "", email: "", message: "" };

function SimulatorPreview() {
  const metricRows = [
    { label: "Technical accuracy", value: 76, delta: "+8 since Tue" },
    { label: "Tradeoff awareness", value: 63, delta: "needs evidence" },
    { label: "Communication", value: 82, delta: "stable" },
  ];

  return (
    <div className="landing-card relative overflow-hidden p-4 sm:p-5">
      <div className="flex items-center justify-between border-b border-white/10 pb-3">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">Live session</p>
          <h2 className="mt-1 text-sm font-semibold text-white">Staff Frontend Interview</h2>
        </div>
        <div className="flex items-center gap-2 rounded-md border border-emerald-400/20 bg-emerald-400/10 px-2.5 py-1 text-[10px] font-semibold text-emerald-300">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-300" />
          recording
        </div>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-lg border border-white/10 bg-black/20 p-4">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase tracking-[0.14em] text-slate-500">Readiness</span>
            <span className="text-[10px] text-slate-400">Updated 3m ago</span>
          </div>
          <p className="mt-4 text-5xl font-bold tracking-tight text-white">74</p>
          <p className="mt-2 text-xs leading-5 text-slate-400">Good signal, but missing failure-mode depth on distributed UI state.</p>
          <div className="mt-5 flex items-center gap-2 text-[11px] text-slate-300">
            <Signal size={13} className="text-sky-300" />
            2 weak topics queued
          </div>
        </div>

        <div className="space-y-3">
          {metricRows.map((item) => (
            <div key={item.label} className="rounded-lg border border-white/10 bg-slate-950/60 p-3">
              <div className="flex items-center justify-between gap-3 text-xs">
                <p className="font-medium text-slate-200">{item.label}</p>
                <p className="font-semibold text-white">{item.value}%</p>
              </div>
              <div className="mt-2 h-1.5 rounded-full bg-slate-800">
                <div className="h-full rounded-full bg-slate-200" style={{ width: `${item.value}%` }} />
              </div>
              <p className="mt-2 text-[10px] text-slate-500">{item.delta}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-3 rounded-lg border border-white/10 bg-slate-950/70 p-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="text-xs font-semibold text-slate-200">Recent activity</p>
          <p className="text-[10px] text-slate-500">Session #18</p>
        </div>
        <div className="mt-3 grid gap-2 text-[11px] text-slate-400">
          <p><span className="text-slate-200">10:42</span> Answer rejected: too short to score reliably</p>
          <p><span className="text-slate-200">10:47</span> Added follow-up on React rendering bottlenecks</p>
          <p><span className="text-slate-200">10:55</span> Resume keywords synced to practice plan</p>
        </div>
      </div>
    </div>
  );
}

export default function Landing() {
  const toast = useToast();
  const [contact, setContact] = useState(initialContact);
  const [contactError, setContactError] = useState("");
  const [contactSuccess, setContactSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function updateContact(field, value) {
    setContact((prev) => ({ ...prev, [field]: value }));
    setContactError("");
    setContactSuccess("");
  }

  function validateContact() {
    if (contact.name.trim().length < 2) return "Enter your full name.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact.email.trim())) return "Enter a valid work email.";
    if (contact.message.trim().length < 12) return "Add a short note about your team or request.";
    return "";
  }

  async function submitContact(event) {
    event.preventDefault();
    const validationError = validateContact();
    if (validationError) {
      setContactError(validationError);
      toast.error(validationError);
      return;
    }

    setSubmitting(true);
    setContactError("");
    setContactSuccess("");
    try {
      await api.post("/contact/messages", {
        name: contact.name.trim(),
        email: contact.email.trim(),
        message: contact.message.trim(),
      });
      setContact(initialContact);
      setContactSuccess("Thanks. We saved your message and will follow up shortly.");
      toast.success("Message sent successfully.");
    } catch (err) {
      const message = getErrorMessage(err);
      setContactError(message);
      toast.error(`Could not send message: ${message}`);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="cinema-bg overflow-x-hidden font-sans">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5 sm:px-6">
        <Logo />
        <div className="hidden items-center gap-7 text-xs font-medium text-slate-400 md:flex">
          <a href="#features" className="transition hover:text-white">Product</a>
          <a href="#outcomes" className="transition hover:text-white">Outcomes</a>
          <a href="#pricing" className="transition hover:text-white">Pricing</a>
          <a href="#contact" className="transition hover:text-white">Contact</a>
        </div>
        <Link to="/login" className="btn-ghost h-9 px-4 text-xs">Sign In</Link>
      </nav>

      <main>
        <section className="mx-auto grid max-w-7xl gap-10 px-5 pb-20 pt-12 sm:px-6 lg:grid-cols-[0.96fr_1.04fr] lg:items-center lg:pb-24 lg:pt-20">
          <motion.div {...fade} className="max-w-2xl">
            <p className="section-label">Interview prep with a stricter signal</p>
            <h1 className="mt-4 text-4xl font-bold leading-[1.08] tracking-tight text-white sm:text-5xl lg:text-[4rem]">
              Know what is ready before the real interview does.
            </h1>
            <p className="mt-5 max-w-xl text-base leading-8 text-slate-300">
              PrismPrep turns resume gaps, mock answers, and role expectations into a focused practice loop for candidates who want honest feedback before it matters.
            </p>
            <div className="mt-7 flex flex-col gap-3 sm:flex-row">
              <Link to="/register" className="btn-primary h-11 px-5 text-sm">
                Start practicing <ArrowRight size={15} />
              </Link>
              <a href="#demo" className="btn-ghost h-11 px-5 text-sm">
                <Play size={14} /> See dashboard
              </a>
            </div>
            <div className="mt-8 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-slate-400">
              <span className="flex items-center gap-2"><Check size={14} className="text-emerald-300" /> No fake pass scores</span>
              <span className="flex items-center gap-2"><Clock3 size={14} className="text-sky-300" /> 10-minute practice loops</span>
              <span className="flex items-center gap-2"><Users size={14} className="text-amber-200" /> Built for serious applicants</span>
            </div>
          </motion.div>

          <motion.div {...fade} id="demo">
            <SimulatorPreview />
          </motion.div>
        </section>

        <section className="border-y border-white/10 bg-white/[0.015]">
          <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-6 sm:px-6 lg:flex-row lg:items-center lg:justify-between">
            <p className="text-xs font-medium uppercase tracking-[0.16em] text-slate-500">Practice patterns inspired by candidates interviewing at</p>
            <div className="grid grid-cols-3 gap-3 sm:grid-cols-6 lg:min-w-[560px]">
              {companyLogos.map((company, index) => (
                <div key={company} className={`rounded-md border border-white/10 px-3 py-2 text-center text-xs font-semibold text-slate-400 ${index % 2 ? "bg-white/[0.02]" : "bg-transparent"}`}>
                  {company}
                </div>
              ))}
            </div>
          </div>
        </section>

        <section id="outcomes" className="mx-auto max-w-7xl px-5 py-16 sm:px-6 sm:py-20">
          <motion.div {...fade} className="grid gap-5 md:grid-cols-3">
            {outcomes.map((item, index) => (
              <div key={item.label} className={`landing-card p-5 ${index === 1 ? "md:translate-y-4" : ""}`}>
                <p className="text-3xl font-bold tracking-tight text-white">{item.value}</p>
                <p className="mt-3 text-sm leading-6 text-slate-400">{item.label}</p>
              </div>
            ))}
          </motion.div>
        </section>

        <section id="features" className="mx-auto max-w-7xl px-5 py-16 sm:px-6">
          <motion.div {...fade} className="max-w-2xl">
            <p className="section-label">Product workspace</p>
            <h2 className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">
              Less theater. More interview evidence.
            </h2>
            <p className="mt-4 text-sm leading-7 text-slate-400">
              The interface is organized around decisions: what to practice, why the score changed, and which answer needs another pass.
            </p>
          </motion.div>

          <div className="mt-10 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {features.map((feature, index) => (
              <motion.div key={feature.title} {...fade} transition={{ ...fade.transition, delay: index * 0.04 }} className={index === 0 ? "lg:col-span-2" : index === 4 ? "lg:-translate-y-3" : ""}>
                <div className={`landing-card h-full p-5 ${index === 2 ? "lg:min-h-[220px]" : "min-h-[188px]"}`}>
                  <div className="mb-5 flex h-9 w-9 items-center justify-center rounded-md border border-white/10 bg-white/[0.03] text-slate-300">
                    <feature.icon size={17} />
                  </div>
                  <h3 className="text-base font-semibold text-white">{feature.title}</h3>
                  <p className="mt-3 text-sm leading-6 text-slate-400">{feature.text}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-5 py-16 sm:px-6">
          <div className="grid gap-5 lg:grid-cols-[0.8fr_1.2fr]">
            <Card className="rounded-lg p-6">
              <p className="section-label">Success metrics</p>
              <h2 className="mt-3 text-2xl font-bold tracking-tight text-white">Measured improvement, not motivational noise.</h2>
              <p className="mt-4 text-sm leading-7 text-slate-400">
                PrismPrep treats invalid answers as invalid, then calibrates real responses against technical depth, communication, tradeoffs, and role alignment.
              </p>
            </Card>
            <div className="grid gap-4 sm:grid-cols-3">
              {successMetrics.map((metric, index) => (
                <div key={metric.label} className={`landing-card p-5 ${index === 1 ? "sm:mt-6" : ""}`}>
                  <p className="text-3xl font-bold text-white">{metric.value}</p>
                  <p className="mt-3 text-sm font-semibold text-slate-200">{metric.label}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">{metric.detail}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-5 py-16 sm:px-6">
          <div className="grid gap-4 lg:grid-cols-3">
            {testimonials.map((item, index) => (
              <div key={item.name} className={`landing-card p-6 ${index === 1 ? "lg:mt-8" : ""}`}>
                <p className="text-sm leading-7 text-slate-300">"{item.quote}"</p>
                <div className="mt-6 border-t border-white/10 pt-4">
                  <p className="text-sm font-semibold text-white">{item.name}</p>
                  <p className="mt-1 text-xs text-slate-500">{item.title}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        <section id="pricing" className="mx-auto max-w-7xl px-5 py-16 sm:px-6">
          <p className="section-label">Pricing</p>
          <h2 className="mt-3 max-w-2xl text-3xl font-bold tracking-tight text-white">Plans that fit a week of prep or a team program.</h2>
          <div className="mt-10 grid gap-4 lg:grid-cols-3">
            {pricing.map((plan, index) => (
              <div key={plan.name} className={`landing-card flex min-h-[260px] flex-col justify-between p-6 ${plan.name === "Pro" ? "border-slate-300/30 bg-white/[0.04]" : ""} ${index === 2 ? "lg:mt-5" : ""}`}>
                <div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-200">{plan.name}</span>
                    {plan.name === "Pro" ? <span className="rounded bg-white px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-slate-950">Popular</span> : null}
                  </div>
                  <p className="mt-6 text-4xl font-bold text-white">{plan.price}</p>
                  <p className="mt-3 text-sm leading-6 text-slate-400">{plan.detail}</p>
                </div>
                <Button className="mt-8 h-10 w-full text-xs">
                  <Check size={14} /> Select {plan.name}
                </Button>
              </div>
            ))}
          </div>
        </section>

        <section id="contact" className="mx-auto max-w-7xl px-5 py-16 sm:px-6">
          <div className="landing-card grid gap-8 p-6 sm:p-8 lg:grid-cols-[0.9fr_1.1fr] lg:p-10">
            <div>
              <p className="section-label">Enterprise contact</p>
              <h2 className="mt-3 text-3xl font-bold tracking-tight text-white">Bring stricter interview practice to a cohort.</h2>
              <p className="mt-4 max-w-md text-sm leading-7 text-slate-400">
                Send a note about the team, role family, or hiring program. Messages are saved for the PrismPrep admin queue.
              </p>
            </div>
            <form className="grid gap-3.5" onSubmit={submitContact} noValidate>
              <label className="sr-only" htmlFor="contact-name">Full name</label>
              <input id="contact-name" className="field h-11 text-sm" placeholder="Full name" value={contact.name} onChange={(event) => updateContact("name", event.target.value)} disabled={submitting} autoComplete="name" />
              <label className="sr-only" htmlFor="contact-email">Work email</label>
              <input id="contact-email" className="field h-11 text-sm" placeholder="Work email" value={contact.email} onChange={(event) => updateContact("email", event.target.value)} disabled={submitting} autoComplete="email" inputMode="email" />
              <label className="sr-only" htmlFor="contact-message">Message</label>
              <textarea id="contact-message" className="field min-h-32 resize-none p-3.5 text-sm leading-6" placeholder="Details about your team..." value={contact.message} onChange={(event) => updateContact("message", event.target.value)} disabled={submitting} />
              {contactError ? <p className="rounded-md border border-rose-400/20 bg-rose-400/10 px-3 py-2 text-xs text-rose-200">{contactError}</p> : null}
              {contactSuccess ? <p className="rounded-md border border-emerald-400/20 bg-emerald-400/10 px-3 py-2 text-xs text-emerald-200">{contactSuccess}</p> : null}
              <Button type="submit" disabled={submitting} className="h-11 w-fit px-5 text-sm">
                {submitting ? <Loader2 size={15} className="animate-spin" /> : <Send size={14} />}
                {submitting ? "Sending..." : "Send Message"}
              </Button>
            </form>
          </div>
        </section>
      </main>

      <footer className="mx-auto flex max-w-7xl flex-col gap-5 border-t border-white/10 px-5 py-8 text-xs text-slate-500 sm:px-6 md:flex-row md:items-center md:justify-between">
        <Logo />
        <p>Copyright 2026 PrismPrep. Built for credible interview preparation.</p>
      </footer>
    </div>
  );
}
