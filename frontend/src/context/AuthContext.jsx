import React, { createContext, useState, useContext, useEffect } from 'react';
import authService from '../services/authService';
import api from '../services/api';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const currentUser = authService.getCurrentUser();
        const token = localStorage.getItem('access_token');
        
        if (currentUser && token) {
          setUser(currentUser);
          try {
            await api.get('/auth/me/');
          } catch (err) {
            if (err.response?.status === 401) {
              await authService.logout();
              setUser(null);
            }
          }
        }
      } catch (error) {
        console.error('Auth check error:', error);
        setUser(null);
      } finally {
        setLoading(false);
      }
    };
    checkAuth();
  }, []);

  const register = async (username, email, password, password2) => {
    try {
      const response = await authService.register(username, email, password, password2);
      
      const loginResult = await authService.login(username, password);
      
      const currentUser = authService.getCurrentUser();
      setUser(currentUser);
      
      return { success: true, data: loginResult };
    } catch (error) {
      console.error('Registration error:', error);
      return {
        success: false,
        error: error.response?.data?.detail || error.response?.data?.message || 'Ошибка регистрации',
      };
    }
  };

  const login = async (username, password) => {
    try {
      const data = await authService.login(username, password);
      
      if (!data.access) {
        throw new Error('No access token received');
      }
      
      const currentUser = authService.getCurrentUser();
      setUser(currentUser);
      
      return { success: true, data };
    } catch (error) {
      console.error('Login error:', error);
      return {
        success: false,
        error: error.response?.data?.detail || error.response?.data?.message || 'Неверное имя пользователя или пароль',
      };
    }
  };

  const logout = async () => {
    await authService.logout();
    setUser(null);
  };

  const value = {
    user,
    loading,
    register,
    login,
    logout,
    isAuthenticated: !!user,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};