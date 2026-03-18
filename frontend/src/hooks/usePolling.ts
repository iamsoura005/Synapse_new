import { useState, useEffect } from 'react';
import api from '@/lib/api';

export function useNegotiationPolling(negotiationId: number | null) {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!negotiationId) return;
    setIsPolling(true);

    const interval = setInterval(async () => {
      try {
        const res = await api.get(`/negotiations/${negotiationId}`);
        setData(res.data);
        
        // Stop polling if terminal state reached
        if (['agreed', 'failed'].includes(res.data.status)) {
          clearInterval(interval);
          setIsPolling(false);
        }
      } catch (err: unknown) {
        clearInterval(interval);
        setError((err as Error).message || 'Error polling negotiation status');
        setIsPolling(false);
      }
    }, 2000); // Poll every 2s

    // Initial fetch
    api.get(`/negotiations/${negotiationId}`)
       .then(res => setData(res.data))
       .catch(err => setError(err.message));

    return () => clearInterval(interval);
  }, [negotiationId]);

  return { data, isPolling, error };
}
