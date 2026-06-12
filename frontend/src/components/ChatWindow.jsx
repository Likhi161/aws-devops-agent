import React, { useState, useRef, useEffect } from 'react';

const ChatWindow = () => {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I am your AWS DevOps Copilot. I can help you manage and query your AWS resources. How can I assist you today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Hardcoded session ID for now
  const sessionId = 'session-1234';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = input.trim();
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          message: userMessage,
        }),
      });

      const data = await response.json();
      setMessages(prev => [...prev, { role: 'assistant', content: data.response }]);
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error communicating with the server.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-[#0f1115]">
      {/* Header */}
      <div className="h-14 border-b border-[#2c3643] flex items-center px-6">
        <h2 className="text-lg font-semibold text-gray-200">Chat Session</h2>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div 
              className={`max-w-[70%] p-4 rounded-lg shadow-md ${
                msg.role === 'user' 
                ? 'bg-aws-blue text-white rounded-br-none' 
                : 'bg-[#1b232e] border border-[#2c3643] text-gray-300 rounded-bl-none'
              }`}
            >
              <div className="whitespace-pre-wrap font-mono text-sm leading-relaxed">
                {msg.content}
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-[#1b232e] border border-[#2c3643] p-4 rounded-lg rounded-bl-none shadow-md flex space-x-2 items-center">
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-[#2c3643] bg-[#1b232e]">
        <div className="max-w-4xl mx-auto relative">
          <textarea
            className="w-full bg-[#0f1115] border border-[#2c3643] rounded-lg p-4 pr-16 text-gray-200 focus:outline-none focus:border-aws-blue focus:ring-1 focus:ring-aws-blue resize-none"
            rows="3"
            placeholder="Ask about EC2 instances, S3 buckets, costs..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
          />
          <button 
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="absolute bottom-4 right-4 bg-aws-blue hover:bg-[#005f8d] text-white p-2 rounded disabled:opacity-50 transition-colors"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
            </svg>
          </button>
        </div>
        <div className="text-center mt-2 text-xs text-gray-500">
          Agent uses Bedrock to interact with AWS resources.
        </div>
      </div>
    </div>
  );
};

export default ChatWindow;
