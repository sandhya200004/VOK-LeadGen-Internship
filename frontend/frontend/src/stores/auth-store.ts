import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { type User } from '@/lib/api';
import { getUser, saveUser, removeToken, getToken } from '@/lib/auth';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isInitialized: boolean;
  lastActivity: number;
  setUser: (user: User | null) => void;
  logout: () => void;
  initialize: () => void;
  updateActivity: () => void;
}

// Session timeout: 8 hours
const SESSION_TIMEOUT = 8 * 60 * 60 * 1000;

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isInitialized: false,
      lastActivity: Date.now(),

      setUser: (user) => {
        if (user) {
          saveUser(user);
          set({ 
            user, 
            isAuthenticated: true, 
            lastActivity: Date.now() 
          });
        } else {
          set({ user: null, isAuthenticated: false });
        }
      },

      logout: () => {
        removeToken();
        localStorage.removeItem('user');
        localStorage.removeItem('auth-storage');
        set({ 
          user: null, 
          isAuthenticated: false, 
          isInitialized: true,
          lastActivity: Date.now()
        });
      },

      initialize: () => {
        const token = getToken();
        const user = getUser();
        const state = get();
        
        // Check if session has expired due to inactivity
        const now = Date.now();
        const timeSinceLastActivity = now - state.lastActivity;
        
        if (token && user && timeSinceLastActivity < SESSION_TIMEOUT) {
          set({ 
            user, 
            isAuthenticated: true, 
            isInitialized: true,
            lastActivity: now
          });
        } else {
          // Session expired or no credentials
          if (timeSinceLastActivity >= SESSION_TIMEOUT) {
            // Clear expired session
            removeToken();
            localStorage.removeItem('user');
            localStorage.removeItem('auth-storage');
          }
          set({ 
            user: null, 
            isAuthenticated: false, 
            isInitialized: true,
            lastActivity: now
          });
        }
      },

      updateActivity: () => {
        set({ lastActivity: Date.now() });
      },
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({ 
        user: state.user, 
        isAuthenticated: state.isAuthenticated,
        lastActivity: state.lastActivity
      }),
      // Hydration happens automatically on mount
      onRehydrateStorage: () => (state) => {
        if (state) {
          state.isInitialized = true;
        }
      },
    }
  )
);

// Update activity on user interaction
if (typeof window !== 'undefined') {
  const updateActivity = () => {
    const state = useAuthStore.getState();
    if (state.isAuthenticated) {
      state.updateActivity();
    }
  };
  
  // Track user activity
  window.addEventListener('mousedown', updateActivity);
  window.addEventListener('keydown', updateActivity);
  window.addEventListener('scroll', updateActivity);
  window.addEventListener('touchstart', updateActivity);
}
