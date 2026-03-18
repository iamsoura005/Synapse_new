"use client";

import { motion } from "framer-motion";
import { ArrowRight, Sparkles, Zap, Shield } from "lucide-react";
import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[90vh] px-4 text-center">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="max-w-3xl"
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 mb-6 text-sm font-medium rounded-full bg-neutral-100 text-neutral-800 border border-neutral-200">
          <Sparkles className="w-4 h-4 text-amber-500" />
          <span>Predictive AgentMesh MVP v0.1</span>
        </div>
        
        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-neutral-900 mb-6 leading-tight">
          Eliminate <br />
          <span className="text-neutral-400">Decision Friction.</span>
        </h1>
        
        <p className="text-lg md:text-xl text-neutral-600 mb-10 max-w-2xl mx-auto">
          Your personal AI agent pre-simulates and negotiates on your behalf. 
          Stop arguing over restaurants, splits, and timelines. Let the algorithm find the optimal compromise.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link 
            href="/dashboard"
            className="flex items-center gap-2 px-8 py-4 bg-black text-white rounded-full font-semibold hover:bg-neutral-800 transition shadow-lg hover:shadow-xl hover:-translate-y-0.5"
          >
            Start Negotiating
            <ArrowRight className="w-5 h-5" />
          </Link>
        </div>
      </motion.div>

      <div className="grid md:grid-cols-3 gap-8 mt-32 max-w-5xl text-left">
        <Feature 
          icon={<Zap className="w-6 h-6 text-indigo-500" />}
          title="Instant Simulation"
          desc="Our engine evaluates 100s of options in milliseconds before the negotiation even begins."
        />
        <Feature 
          icon={<Shield className="w-6 h-6 text-emerald-500" />}
          title="Shadow Negotiation"
          desc="Agents argue on your behalf based on your dynamic personality profile and flexibility."
        />
        <Feature 
          icon={<Sparkles className="w-6 h-6 text-amber-500" />}
          title="Optimal Agreement"
          desc="Mathematical satisfaction maximized. Disputes resolved effortlessly."
        />
      </div>
    </div>
  );
}

function Feature({ icon, title, desc }: { icon: React.ReactNode, title: string, desc: string }) {
  return (
    <div className="p-6 rounded-2xl bg-white border border-neutral-100 shadow-sm">
      <div className="w-12 h-12 rounded-full bg-neutral-50 flex items-center justify-center mb-4 border border-neutral-200">
        {icon}
      </div>
      <h3 className="font-semibold text-lg text-neutral-900 mb-2">{title}</h3>
      <p className="text-neutral-600 leading-relaxed">{desc}</p>
    </div>
  );
}
