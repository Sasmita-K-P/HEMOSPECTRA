import React, { useState, useEffect } from 'react';
import Layout from './components/Layout';
import Home from './pages/Home';
import Scan from './pages/Scan';
import ResultDetail from './pages/ResultDetail';
import History from './pages/History';
import Profile from './pages/Profile';
import Auth from './pages/Auth';
import { ViewState, AnalysisResult, User } from './types';
import { storageService } from './services/storage';

const App: React.FC = () => {
  const [user, setUser] = useState<User | null>(null);
  const [currentView, setCurrentView] = useState<ViewState>('HOME');
  const [history, setHistory] = useState<AnalysisResult[]>([]);
  const [selectedResult, setSelectedResult] = useState<AnalysisResult | null>(null);
  const [isLoadingAuth, setIsLoadingAuth] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const currentUser = await storageService.getCurrentUser();
        if (currentUser) {
          setUser(currentUser);
          const userHistory = await storageService.getUserHistory(currentUser.id);
          setHistory(userHistory);
        }
      } catch (err) {
        console.error('Auth check failed:', err);
      } finally {
        setIsLoadingAuth(false);
      }
    };
    checkAuth();
  }, []);

  const handleLogin = async (loggedInUser: User) => {
    setUser(loggedInUser);
    // Load history for this specific user
    try {
      const userHistory = await storageService.getUserHistory(loggedInUser.id);
      setHistory(userHistory);
    } catch (err) {
      console.error('Failed to load history:', err);
      setHistory([]);
    }
    setCurrentView('HOME');
  };

  const handleLogout = () => {
    setUser(null);
    setHistory([]);
    setSelectedResult(null);
    setCurrentView('HOME');
  };

  const handleUserUpdate = (updatedUser: User) => {
    setUser(updatedUser);
  };

  const handleScanComplete = async (result: AnalysisResult) => {
    if (!user) return;

    try {
      // Save to database
      await storageService.saveScan(user.id, result);
      // Reload history from database
      const updatedHistory = await storageService.getUserHistory(user.id);
      setHistory(updatedHistory);

      setSelectedResult(result);
      setCurrentView('RESULT');
    } catch (err) {
      console.error('Failed to save scan:', err);
    }
  };

  const handleSelectFromHistory = (result: AnalysisResult) => {
    setSelectedResult(result);
    setCurrentView('RESULT');
  };

  const renderContent = () => {
    switch (currentView) {
      case 'HOME':
        return <Home onNavigate={setCurrentView} lastResult={history.length > 0 ? history[history.length - 1] : null} onViewReport={handleSelectFromHistory} />;
      case 'SCAN':
        return <Scan onResult={handleScanComplete} onCancel={() => setCurrentView('HOME')} />;
      case 'RESULT':
        return selectedResult ? (
          <ResultDetail
            result={selectedResult}
            onBack={() => setCurrentView('HOME')}
          />
        ) : (
          <Home onNavigate={setCurrentView} lastResult={null} />
        );
      case 'HISTORY':
        return <History history={history} onSelect={handleSelectFromHistory} />;
      case 'PROFILE':
        return user ? (
          <Profile user={user} onLogout={handleLogout} onUpdateUser={handleUserUpdate} />
        ) : null;
      default:
        return <Home onNavigate={setCurrentView} lastResult={null} />;
    }
  };

  // Log view changes so we can verify navigation works
  useEffect(() => {
    console.log('View changed to', currentView);
  }, [currentView]);

  if (isLoadingAuth) {
    return <div className="min-h-screen bg-slate-50 flex items-center justify-center text-teal-600">Loading...</div>;
  }

  if (!user) {
    return <Auth onLogin={handleLogin} />;
  }

  return (
    <Layout currentView={currentView} onChangeView={setCurrentView}>
      {renderContent()}
    </Layout>
  );
};

export default App;
