"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Plus, Users, Play } from "lucide-react";
import api from "@/lib/api";

type Agent = { id: number, user_id: number, personality: { name: string; budget: number; [key: string]: unknown } };

export default function Dashboard() {
  const router = useRouter();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [intent, setIntent] = useState("Plan dinner under 500");
  const [selectedAgentA, setSelectedAgentA] = useState<number | "">("");
  const [selectedAgentB, setSelectedAgentB] = useState<number | "">("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // In MVP, we fetch agents via a loop or assume 1 and 2 exist from seed
    // We'll mock a fetch or just allow user to type IDs for MVP
    setAgents([
      { id: 1, user_id: 1, personality: { name: "Alice (Veg, Flex 0.8)", budget: 500 } },
      { id: 2, user_id: 2, personality: { name: "Bob (Non-veg, Flex 0.5)", budget: 400 } },
    ]);
    setSelectedAgentA(1);
    setSelectedAgentB(2);
  }, []);

  const handleStart = async () => {
    if (!selectedAgentA || !selectedAgentB || !intent) return;
    setLoading(true);
    try {
      const { data } = await api.post("/negotiations/", {
        agent_a_id: selectedAgentA,
        agent_b_id: selectedAgentB,
        intent
      });
      router.push(`/negotiate?id=${data.negotiation_id}`);
    } catch (error) {
      console.error(error);
      alert("Failed to start negotiation");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <div className="mb-10">
        <h1 className="text-3xl font-bold tracking-tight text-neutral-900 mb-2">Dashboard</h1>
        <p className="text-neutral-500">Configure your agents and launch a new scenario.</p>
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        
        {/* Scenario Configurator */}
        <div className="bg-white p-6 rounded-2xl border border-neutral-200 shadow-sm">
          <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <Play className="w-5 h-5 text-indigo-500" />
            New Simulation
          </h2>
          
          <div className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">Your Agent</label>
              <select 
                value={selectedAgentA}
                onChange={(e) => setSelectedAgentA(Number(e.target.value))}
                className="w-full bg-neutral-50 border border-neutral-200 rounded-lg p-3 text-sm focus:ring-2 focus:ring-black outline-none"
              >
                {agents.map(a => <option key={a.id} value={a.id}>Agent {a.id} - {a.personality.name}</option>)}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">Target Agent</label>
              <select 
                value={selectedAgentB}
                onChange={(e) => setSelectedAgentB(Number(e.target.value))}
                className="w-full bg-neutral-50 border border-neutral-200 rounded-lg p-3 text-sm focus:ring-2 focus:ring-black outline-none"
              >
                {agents.map(a => <option key={a.id} value={a.id}>Agent {a.id} - {a.personality.name}</option>)}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-neutral-700 mb-1">Intent / Scenario</label>
              <textarea 
                rows={3}
                value={intent}
                onChange={(e) => setIntent(e.target.value)}
                placeholder="e.g. Plan dinner under 500"
                className="w-full bg-neutral-50 border border-neutral-200 rounded-lg p-3 text-sm focus:ring-2 focus:ring-black outline-none resize-none"
              />
            </div>

            <button 
              onClick={handleStart}
              disabled={loading}
              className="w-full py-3 bg-black text-white rounded-lg font-medium hover:bg-neutral-800 transition disabled:opacity-50"
            >
              {loading ? "Initializing..." : "Run Simulation & Negotiate"}
            </button>
          </div>
        </div>

        {/* Recent History */}
        <div className="bg-neutral-50 p-6 rounded-2xl border border-neutral-200">
           <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <Users className="w-5 h-5 text-neutral-500" />
            Active Agents
          </h2>
          <div className="space-y-3">
             {agents.map((a) => (
               <div key={a.id} className="p-4 bg-white border border-neutral-200 rounded-xl flex justify-between items-center">
                 <div>
                   <p className="font-medium text-sm text-neutral-900">Agent #{a.id}</p>
                   <p className="text-xs text-neutral-500 mt-1">{a.personality.name}</p>
                 </div>
                 <span className="text-xs font-semibold px-2 py-1 bg-neutral-100 text-neutral-600 rounded">
                   Budget: ₹{a.personality.budget}
                 </span>
               </div>
             ))}
             <button className="w-full py-3 border border-dashed border-neutral-300 text-neutral-500 rounded-xl text-sm font-medium hover:bg-neutral-100 transition flex items-center justify-center gap-2">
               <Plus className="w-4 h-4" /> Add Agent
             </button>
          </div>
        </div>

      </div>
    </div>
  );
}
