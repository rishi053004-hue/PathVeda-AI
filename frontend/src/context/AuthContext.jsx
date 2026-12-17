import React, { createContext, useContext, useEffect, useState } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('cg_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshProfile = async () => {
    const token = localStorage.getItem('cg_token');
    if (!token) {
      setProfile(null);
      setLoading(false);
      return;
    }
    try {
      const [meRes, profRes] = await Promise.all([api.get('/auth/me'), api.get('/students/me')]);
      setUser(meRes.data.user);
      localStorage.setItem('cg_user', JSON.stringify(meRes.data.user));
      setProfile(profRes.data.profile);
    } catch {
      localStorage.removeItem('cg_token');
      localStorage.removeItem('cg_user');
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshProfile();
  }, []);

  const login = async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password });
    localStorage.setItem('cg_token', data.token);
    localStorage.setItem('cg_user', JSON.stringify(data.user));
    setUser(data.user);
    const profRes = await api.get('/students/me');
    setProfile(profRes.data.profile);
    return data.user;
  };

  const register = async (payload) => {
    const { data } = await api.post('/auth/register', payload);
    localStorage.setItem('cg_token', data.token);
    localStorage.setItem('cg_user', JSON.stringify(data.user));
    setUser(data.user);
    const profRes = await api.get('/students/me');
    setProfile(profRes.data.profile);
    return data.user;
  };

  const logout = () => {
    localStorage.removeItem('cg_token');
    localStorage.removeItem('cg_user');
    setUser(null);
    setProfile(null);
  };

  return (
    <AuthContext.Provider value={{ user, profile, setProfile, loading, login, register, logout, refreshProfile }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
