import { BarChart3, BrainCircuit, FileSearch, LineChart, LockKeyhole, Sparkles } from "lucide-react";

export const features = [
  {
    icon: BrainCircuit,
    title: "Adaptive AI interviews",
    text: "Gemini creates role-specific questions from your target role, selected topics, and resume signals.",
  },
  {
    icon: FileSearch,
    title: "Resume intelligence",
    text: "Upload PDF, DOCX, or text resumes and turn experience into focused practice plans.",
  },
  {
    icon: LineChart,
    title: "Performance analytics",
    text: "Track score trends, topic gaps, streaks, and improvement velocity across practice sessions.",
  },
  {
    icon: LockKeyhole,
    title: "Secure by default",
    text: "JWT authentication, validated API contracts, and MongoDB persistence built for deployment.",
  },
  {
    icon: BarChart3,
    title: "Weakness mapping",
    text: "Topic-wise scoring highlights where to rehearse next before the real interview.",
  },
  {
    icon: Sparkles,
    title: "Premium workspace",
    text: "A cinematic, dark product interface designed to feel serious, calm, and motivating.",
  },
];

export const testimonials = [
  {
    quote: "PrismPrep made my practice less vague. I knew which answers were shallow and where to add system design detail.",
    name: "Maya R.",
    title: "Product Engineer, Series B fintech",
  },
  {
    quote: "The resume pass found missing keywords I had actually used at work. Two weeks later I had onsite loops at three companies.",
    name: "Arjun K.",
    title: "Backend Engineer",
  },
  {
    quote: "The scoring feels strict in the right way. It stopped rewarding filler and pushed me to give evidence.",
    name: "Elena V.",
    title: "Frontend Lead",
  },
];

export const outcomes = [
  { value: "41%", label: "average lift in structured-answer scores after 7 sessions" },
  { value: "2.3x", label: "more role keywords retained in optimized resumes" },
  { value: "18 min", label: "median time to identify the next practice focus" },
];

export const companyLogos = ["Stripe", "Atlassian", "Notion", "Linear", "Rippling", "Vercel"];

export const successMetrics = [
  { label: "Mock-to-onsite conversion", value: "34%", detail: "self-reported by active users" },
  { label: "Interview readiness delta", value: "+22", detail: "median score gain over 10 days" },
  { label: "Low-effort answer rejection", value: "100%", detail: "gibberish blocked before scoring" },
];

export const pricing = [
  { name: "Starter", price: "$0", detail: "Resume parsing, 5 AI sessions, basic analytics" },
  { name: "Pro", price: "$19", detail: "Unlimited practice, Gemini scoring, advanced topic plans" },
  { name: "Teams", price: "$79", detail: "Shared dashboards, role libraries, cohort analytics" },
];
