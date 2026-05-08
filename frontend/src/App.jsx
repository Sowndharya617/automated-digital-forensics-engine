import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Analytics from './pages/Analytics';
import Correlation from './pages/Correlation';
import Alerts from './pages/Alerts';
import Profiles from './pages/Profiles';

const PAGE_TITLES = {
  '/dashboard': 'Command Center',
  '/analytics': 'Advanced Analytics',
  '/correlation': 'Crime Correlation',
  '/alerts': 'Intelligence Alerts',
  '/profiles': 'Criminal Profiles',
};

export default function App() {
  const [auth, setAuth] = useState(() => {
    const saved = localStorage.getItem('forensic_auth');
    return saved ? JSON.parse(saved) : null;
  });
  const [analysisData, setAnalysisData] = useState(null);

  const handleLogin = (data) => {
    setAuth(data);
    localStorage.setItem('forensic_auth', JSON.stringify(data));
  };

  const handleLogout = () => {
    setAuth(null);
    setAnalysisData(null);
    localStorage.removeItem('forensic_auth');
  };

  if (!auth) return <Login onLogin={handleLogin} />;

  const alertCount = (analysisData?.human_alerts?.length || 0) + (analysisData?.alerts?.length || 0);

  return (
    <BrowserRouter>
      <div className="flex min-h-screen bg-grid" style={{ background: '#060a14' }}>
        <Sidebar user={auth.user} onLogout={handleLogout} />
        <main className="flex-1 ml-[260px]">
          <NavbarRouter alertCount={alertCount} />
          <div className="p-8 max-w-[1400px] mx-auto">
            <Routes>
              <Route path="/dashboard" element={<Dashboard analysisData={analysisData} setAnalysisData={setAnalysisData} />} />
              <Route path="/analytics" element={<Analytics analysisData={analysisData} />} />
              <Route path="/correlation" element={<Correlation analysisData={analysisData} />} />
              <Route path="/alerts" element={<Alerts analysisData={analysisData} />} />
              <Route path="/profiles" element={<Profiles analysisData={analysisData} />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </div>
        </main>
      </div>
    </BrowserRouter>
  );
}

function NavbarRouter({ alertCount }) {
  const [title, setTitle] = useState('Command Center');

  useEffect(() => {
    const update = () => {
      const path = window.location.pathname;
      setTitle(PAGE_TITLES[path] || 'Command Center');
    };
    update();
    window.addEventListener('popstate', update);
    const observer = new MutationObserver(update);
    observer.observe(document.body, { childList: true, subtree: true });
    return () => { window.removeEventListener('popstate', update); observer.disconnect(); };
  }, []);

  return <Navbar title={title} alertCount={alertCount} />;
}
