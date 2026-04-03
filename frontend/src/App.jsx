import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { AlertCircle, CheckCircle, Clock, Tag, RefreshCw } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/tickets';

function App() {
  const [message, setMessage] = useState('');
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastAnalyzed, setLastAnalyzed] = useState(null);

  useEffect(() => {
    fetchTickets();
  }, []);

  const fetchTickets = async () => {
    try {
      const response = await axios.get(API_BASE_URL);
      setTickets(response.data);
    } catch (err) {
      console.error("Failed to fetch tickets", err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!message.trim()) return;

    setLoading(true);
    setError(null);
    setLastAnalyzed(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/analyze`, { message });
      setLastAnalyzed(response.data);
      setMessage('');
      fetchTickets();
    } catch (err) {
      if (err.response?.data?.detail) {
        // Handle FastAPI/Pydantic validation errors which are often arrays
        if (Array.isArray(err.response.data.detail)) {
          setError(err.response.data.detail[0].msg);
        } else {
          setError(err.response.data.detail);
        }
      } else {
        setError("Network error or server failure. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  const priorityColor = (pri) => `priority-badge-${pri} px-2 py-1 rounded text-xs border`;

  return (
    <div className="min-h-screen p-8 bg-gray-50 flex flex-col md:flex-row gap-8 max-w-7xl mx-auto">
      {/* Left Column: Form & Result */}
      <div className="w-full md:w-1/3 flex flex-col gap-6">
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
          <h1 className="text-2xl font-bold mb-4 text-gray-800 flex items-center gap-2">
            <RefreshCw className="text-blue-600" />
            Ticket Triage
          </h1>
          
          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Submit a Support Ticket
              </label>
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none min-h-[120px]"
                placeholder="Describe the issue... (e.g. 'I need a refund asap!')"
              />
            </div>
            
            <button
              type="submit"
              disabled={loading || !message.trim()}
              className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition disabled:opacity-50"
            >
              {loading ? 'Analyzing...' : 'Analyze Ticket'}
            </button>
          </form>

          {error && (
            <div className="mt-4 p-3 bg-red-50 text-red-700 rounded-lg flex items-start gap-2">
              <AlertCircle size={18} className="mt-0.5" />
              <span>{error}</span>
            </div>
          )}
        </div>

        {lastAnalyzed && (
          <div className="bg-blue-50 border border-blue-100 p-6 rounded-xl shadow-sm animate-fade-in-up">
            <h2 className="text-lg font-semibold mb-4 text-blue-900 border-b border-blue-200 pb-2">
              Analysis Result
            </h2>
            
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-blue-700 font-medium text-xs uppercase mb-1">Category</p>
                <p className="font-semibold">{lastAnalyzed.category}</p>
              </div>
              
              <div>
                <p className="text-blue-700 font-medium text-xs uppercase mb-1">Priority</p>
                <span className={priorityColor(lastAnalyzed.priority)}>{lastAnalyzed.priority}</span>
              </div>
              
              <div className="col-span-2">
                <p className="text-blue-700 font-medium text-xs uppercase mb-1">Confidence</p>
                <div className="w-full bg-blue-200 rounded-full h-2.5 mb-1">
                  <div className="bg-blue-600 h-2.5 rounded-full" style={{ width: `${lastAnalyzed.confidence_score * 100}%` }}></div>
                </div>
                <p className="text-xs text-blue-800 text-right">{Math.round(lastAnalyzed.confidence_score * 100)}%</p>
              </div>

              {lastAnalyzed.keywords.length > 0 && (
                <div className="col-span-2 space-y-1">
                  <p className="text-blue-700 font-medium text-xs uppercase mb-1 flex items-center gap-1">
                    <Tag size={12} /> Keywords Extracted
                  </p>
                  <div className="flex flex-wrap gap-1">
                    {lastAnalyzed.keywords.map((kw, i) => (
                      <span key={i} className="bg-white text-blue-800 text-[10px] px-2 py-0.5 rounded border border-blue-200">{kw}</span>
                    ))}
                  </div>
                </div>
              )}

              {lastAnalyzed.urgency_signals.length > 0 && (
                <div className="col-span-2 space-y-1">
                  <p className="text-red-700 font-medium text-xs uppercase mb-1 flex items-center gap-1">
                    <AlertCircle size={12} /> Urgency Signals
                  </p>
                  <div className="flex flex-wrap gap-1">
                    {lastAnalyzed.urgency_signals.map((sig, i) => (
                      <span key={i} className="bg-red-100 text-red-800 text-[10px] px-2 py-0.5 rounded border border-red-200">{sig}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Right Column: Ticket History */}
      <div className="w-full md:w-2/3 bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex flex-col h-full h-[80vh]">
        <h2 className="text-xl font-bold mb-4 text-gray-800 flex items-center gap-2">
          <Clock className="text-gray-500" />
          Recent Tickets
        </h2>
        
        <div className="overflow-y-auto flex-1 pr-2 space-y-4">
          {tickets.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No tickets analyzed yet.</p>
          ) : (
            tickets.map((t) => (
              <div key={t.id} className="border border-gray-100 p-4 rounded-lg hover:shadow-md transition">
                <div className="flex justify-between items-start mb-2">
                  <span className={priorityColor(t.priority)}>{t.priority}</span>
                  <span className="text-xs text-gray-400">
                    {new Date(t.created_at).toLocaleString()}
                  </span>
                </div>
                
                <p className="text-gray-800 mb-3 text-sm">{t.message}</p>
                
                <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs">
                  <span className="text-gray-600"><span className="font-medium text-gray-800">Category:</span> {t.category}</span>
                  <span className="text-gray-600"><span className="font-medium text-gray-800">Confidence:</span> {Math.round(t.confidence_score * 100)}%</span>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
