import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Investigation from './pages/Investigation';
import LocalDemo from './pages/LocalDemo';

function PrototypeFrame({ children }: { children: React.ReactNode }) {
  return <>
    {children}
    <div className="fixed bottom-3 left-3 right-3 z-[100] flex flex-wrap items-center justify-center gap-3 border border-[#E8913C]/60 bg-[#101317] p-3 text-xs text-[#EDE7DC] shadow-xl">
      <span>Original visual prototype · mock data only · do not enter real credentials</span>
      <Link to="/local-demo" className="rounded border border-[#E8913C] px-3 py-2 font-bold text-[#E8913C]">Open working local demo →</Link>
    </div>
  </>;
}
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<PrototypeFrame><Landing /></PrototypeFrame>} />
        <Route path="/login" element={<PrototypeFrame><Login /></PrototypeFrame>} />
        <Route path="/dashboard" element={<PrototypeFrame><Dashboard /></PrototypeFrame>} />
        <Route path="/investigation/:id" element={<PrototypeFrame><Investigation /></PrototypeFrame>} />
        <Route path="/local-demo" element={<LocalDemo />} />
      </Routes>
    </BrowserRouter>
  );
}
