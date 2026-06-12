import React from 'react'
import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'
import ResourceSummary from './components/ResourceSummary'

function App() {
  return (
    <div className="flex h-screen bg-[#0f1115] text-aws-light overflow-hidden font-sans">
      <Sidebar />
      <ChatWindow />
      <ResourceSummary />
    </div>
  )
}

export default App
