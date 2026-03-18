"use client";

import { useSearchParams } from 'next/navigation';
import { useNegotiationPolling } from '@/hooks/usePolling';
import { motion } from 'framer-motion';
import { CheckCircle2, XCircle, Loader2 } from 'lucide-react';
import Link from 'next/link';
import { Suspense } from 'react';

function NegotiateContent() {
  const searchParams = useSearchParams();
  const idParam = searchParams.get('id');
  const negotiationId = idParam ? parseInt(idParam) : null;
  
  const { data, isPolling, error } = useNegotiationPolling(negotiationId);

  if (!negotiationId) {
    return <div className="p-12 text-center text-neutral-500">No negotiation ID provided.</div>;
  }

  if (error) {
    return <div className="p-12 text-center text-red-500">Error: {error}</div>;
  }

  if (!data) {
    return <div className="p-20 flex justify-center"><Loader2 className="w-8 h-8 animate-spin text-neutral-400" /></div>;
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <div className="flex justify-between items-center mb-10">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-neutral-900 mb-2">Negotiation #{(data as any).id}</h1>
          <p className="text-neutral-500">Intent: &quot;{(data as any).intent}&quot;</p>
        </div>
        <StatusBadge status={(data as any).status as string} />
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        
        {/* Real-Time Transcript */}
        <div className="bg-white rounded-2xl border border-neutral-200 shadow-sm flex flex-col h-[500px] overflow-hidden">
          <div className="bg-neutral-50 border-b border-neutral-200 p-4 font-semibold flex items-center gap-2">
             <div className="flex -space-x-2">
                <div className="w-8 h-8 rounded-full border-2 border-white bg-indigo-500 flex items-center justify-center text-white text-xs">A</div>
                <div className="w-8 h-8 rounded-full border-2 border-white bg-emerald-500 flex items-center justify-center text-white text-xs">B</div>
             </div>
             <span>Live Transcript</span>
          </div>
          
          <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-neutral-50">
            {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
            {(data as any).rounds?.map((round: any, i: number) => {
              const isA = round.agent_id === (data as any).agent_a_id;
              return (
                <motion.div 
                  initial={{ opacity: 0, scale: 0.95, y: 10 }}
                  animate={{ opacity: 1, scale: 1, y: 0 }}
                  key={i} 
                  className={`flex ${isA ? 'justify-end' : 'justify-start'}`}
                >
                  <div className={`p-4 rounded-2xl max-w-[85%] ${isA ? 'bg-indigo-600 text-white rounded-tr-sm' : 'bg-white border text-neutral-800 rounded-tl-sm'}`}>
                    <div className="text-xs mb-1 opacity-80 font-medium">
                      Agent {isA ? 'A' : 'B'} • Round {round.round_no}
                    </div>
                    <div>
                       {isA ? "I propose " : "Counter offer: "} <span className="font-semibold">{round.offer.label}</span>
                    </div>
                    <div className="mt-2 text-xs opacity-80 flex gap-2">
                       <span>Split: ₹{round.offer.cost_split[0]} / ₹{round.offer.cost_split[1]}</span>
                       <span>| Concession: {round.offer.concession}</span>
                    </div>
                  </div>
                </motion.div>
              );
            })}
            {isPolling && (
              <motion.div 
                initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                className="flex justify-center py-4"
              >
                 <span className="flex items-center gap-2 text-sm text-neutral-400">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Agents are thinking...
                 </span>
              </motion.div>
            )}
          </div>
        </div>

        {/* Results Panel */}
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-2xl border border-neutral-200 shadow-sm relative overflow-hidden">
             
             {(data as any).status === 'agreed' ? (
               <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                 <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/10 rounded-full blur-3xl" />
                 <h2 className="font-semibold text-lg mb-4 flex items-center gap-2">
                   <CheckCircle2 className="w-6 h-6 text-emerald-500" />
                   Agreement Reached
                 </h2>
                 <div className="space-y-4">
                   <div>
                     <p className="text-sm text-neutral-500">Decision</p>
                     <p className="font-medium text-lg">{(data as any).result?.decision || "Unknown"}</p>
                   </div>
                   <div className="grid grid-cols-2 gap-4">
                     <div>
                       <p className="text-sm text-neutral-500">Cost Split</p>
                       <p className="font-medium">₹{(data as any).result?.split?.[0]} / ₹{(data as any).result?.split?.[1]}</p>
                     </div>
                     <div>
                       <p className="text-sm text-neutral-500">Confidence</p>
                       <p className="font-medium text-emerald-600">{((data as any).result?.confidence * 100).toFixed(1)}%</p>
                     </div>
                   </div>
                   <div className="pt-4 border-t border-neutral-100">
                     <p className="text-xs font-mono text-neutral-400 break-all bg-neutral-50 p-2 rounded">
                       Proof: {(data as any).proof_hash}
                     </p>
                   </div>
                 </div>
               </motion.div>
             ) : (data as any).status === 'failed' ? (
                <div className="text-center py-10">
                   <XCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
                   <h2 className="font-semibold text-lg text-neutral-900">Negotiation Failed</h2>
                   <p className="text-neutral-500 text-sm mt-2">The agents could not reach a compromise within the round limit.</p>
                </div>
             ) : (
                <div className="text-center py-20 flex flex-col items-center">
                  <div className="w-16 h-16 border-4 border-neutral-100 border-t-indigo-500 rounded-full animate-spin mb-4" />
                  <p className="font-medium text-neutral-600">Shadow Negotiation Active</p>
                  <p className="text-sm text-neutral-400 mt-1">Simulating outcomes in background...</p>
                </div>
             )}
          </div>
          
          <Link href="/dashboard" className="block w-full py-4 bg-neutral-100 text-neutral-600 font-medium text-center rounded-xl hover:bg-neutral-200 transition">
             Back to Dashboard
          </Link>
        </div>

      </div>
    </div>
  );
}

export default function Negotiate() {
  return (
    <Suspense fallback={<div className="p-20 flex justify-center"><Loader2 className="w-8 h-8 animate-spin text-neutral-400" /></div>}>
      <NegotiateContent />
    </Suspense>
  );
}

function StatusBadge({ status }: { status: string }) {
  if (status === 'agreed') return <span className="px-3 py-1 rounded-full bg-emerald-100 text-emerald-700 text-sm font-medium">Agreed</span>;
  if (status === 'failed') return <span className="px-3 py-1 rounded-full bg-red-100 text-red-700 text-sm font-medium">Failed</span>;
  return <span className="px-3 py-1 rounded-full bg-yellow-100 text-yellow-700 text-sm font-medium flex items-center gap-2"><Loader2 className="w-4 h-4 animate-spin"/> {status.charAt(0).toUpperCase() + status.slice(1)}</span>;
}
