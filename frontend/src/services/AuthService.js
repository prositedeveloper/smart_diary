import api from './api';

const authService = {
  async register(username, email, password, password2) {
    const response = await api.post('/auth/register/', {
      username,
      email,
      password,
      password2,
    });
    return response.data;
  },

  async login(username, password) {
    const response = await api.post('/auth/login/', {
      username,
      password,
    });
    
    console.log('Login response:', response.data); 
    
    if (response.data.access) {
      localStorage.setItem('access_token', response.data.access);
      localStorage.setItem('refresh_token', response.data.refresh);
      
      if (response.data.user) {
        localStorage.setItem('user', JSON.stringify(response.data.user));
      } else {
        localStorage.setItem('user', JSON.stringify({
          username: response.data.username || 'User',
          email: response.data.email || ''
        }));
      }
    }
    return response.data;
  },

  async logout() {
    const refreshToken = localStorage.getItem('refresh_token');
    try {
      if (refreshToken) {
        await api.post('/auth/logout/', { refresh: refreshToken });
      }
    } catch (error) {
      console.error('Logout error:', error.response?.data);
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
    }
  },

  getCurrentUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  },

  isAuthenticated() {
    return !!localStorage.getItem('access_token');
  },
};

export default authService;