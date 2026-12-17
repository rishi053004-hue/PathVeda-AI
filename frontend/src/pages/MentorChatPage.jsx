import React, { useState } from 'react';
import { Bot, Send, Sparkles, User } from 'lucide-react';
import api from '../services/api';

const INITIAL_PROMPTS = [
  'Give me a 4-week study plan',
  'Which skills am I missing most?',
  'What projects should I build?',
  'Compare my top 2 career matches',
  'How can I improve my ATS resume score?',
];

export default function MentorChatPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Hello! I am your PathVeda AI Mentor. I have live access to your skills, Scikit-learn ML predictions, skill gaps, and ATS resume report. Ask me for a 4-week roadmap, project ideas, or interview prep!',
      suggestions: INITIAL_PROMPTS,
    },
  ]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);

  const sendMessage = async (textToSend) => {
    const query = (textToSend ?? input).trim();
    if (!query || sending) return;

    setMessages((prev) => [...prev, { role: 'user', text: query }]);
    if (!textToSend) setInput('');
    setSending(true);

    try {
      const { data } = await api.post('/mentor/chat', { message: query });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: data.reply,
          suggestions: data.suggestedPrompts || [],
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: 'Sorry, I could not reach the mentor service right now.' },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="flex h-[calc(100vh-10rem)] flex-col rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <div className="flex items-center gap-3 border-b border-slate-200 bg-slate-900 px-6 py-4 text-white">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600">
          <Bot className="h-5 w-5" />
        </div>
        <div>
          <h2 className="text-base font-bold">PathVeda AI Mentor</h2>
          <p className="text-xs text-slate-300">Context-aware guidance synced with your live Python FastAPI profile</p>
        </div>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-6 bg-slate-50">
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-indigo-600 text-white">
                <Sparkles className="h-4 w-4" />
              </div>
            )}
            <div
              className={`max-w-2xl rounded-2xl px-4 py-3 text-sm whitespace-pre-line leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-indigo-600 text-white'
                  : 'border border-slate-200 bg-white text-slate-800 shadow-sm'
              }`}
            >
              {msg.text}
              {msg.suggestions?.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1.5 border-t border-slate-100 pt-3">
                  {msg.suggestions.map((s) => (
                    <button
                      key={s}
                      onClick={() => sendMessage(s)}
                      className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              )}
            </div>
            {msg.role === 'user' && (
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-slate-800 text-white">
                <User className="h-4 w-4" />
              </div>
            )}
          </div>
        ))}
        {sending && (
          <div className="text-xs font-medium text-slate-400">AI Mentor is analyzing your profile...</div>
        )}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage();
        }}
        className="flex items-center gap-3 border-t border-slate-200 bg-white p-4"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about study plans, projects, skill gaps, or resume feedback..."
          className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm outline-none focus:border-indigo-500"
        />
        <button
          type="submit"
          disabled={sending || !input.trim()}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          Send
        </button>
      </form>
    </div>
  );
}
