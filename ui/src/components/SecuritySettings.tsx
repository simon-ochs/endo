import React from 'react';
import { useNavigate } from 'react-router-dom';
import authService from '../services/auth';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import { ApiError } from '../types';

const SecuritySettings: React.FC = () => {
  const navigate = useNavigate();
  const { addToast } = useToast();
  const { logout } = useAuth();

  const handleDeactivateAccount = async () => {
    try {
      await authService.deactivateAccount();
      await logout();
      addToast('Account deactivated successfully.', 'success');
      navigate('/login');
    } catch (err) {
      const error = err as ApiError;
      addToast(error.message || 'Failed to deactivate account. Please try again.', 'error');
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <h2 className="card-title">Account Security</h2>
        <p className="card-description">
          Manage your account security and data.
        </p>
      </div>

      <div className="mb-6">
        <div className="mb-4">
          <h4 style={{ fontSize: '0.9rem', fontWeight: 500, marginBottom: '0.25rem' }}>Account Deactivation</h4>
          <p className="text-sm text-muted" style={{ margin: 0 }}>
            Temporarily disable your account. You can reactivate by logging in again.
          </p>
        </div>
        <button onClick={handleDeactivateAccount} className="btn btn-secondary btn-single">
          Deactivate Account
        </button>
      </div>
    </div>
  );
};

export default SecuritySettings;