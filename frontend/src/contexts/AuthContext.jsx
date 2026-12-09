import React, { createContext, useContext, useState, useEffect } from 'react';
import { Amplify } from 'aws-amplify';
import { getCurrentUser, fetchAuthSession, signIn, signOut, signUp, confirmSignUp } from 'aws-amplify/auth';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const cognitoConfig = {
    Auth: {
      Cognito: {
        userPoolId: import.meta.env.VITE_COGNITO_USER_POOL_ID,
        userPoolClientId: import.meta.env.VITE_COGNITO_CLIENT_ID,
        signUpVerificationMethod: 'code'
      }
    }
  };

  useEffect(() => {
    Amplify.configure(cognitoConfig);
    checkUser();
  }, []);

  const checkUser = async () => {
    try {
      const currentUser = await getCurrentUser();
      const session = await fetchAuthSession();
      setUser({ ...currentUser, token: session.tokens.idToken.toString() });
    } catch (err) {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const login = async (email, password) => {
    const result = await signIn({ username: email, password });
    await checkUser();
    return result;
  };

  const logout = async () => {
    await signOut();
    setUser(null);
  };

  const register = async (email, password) => {
    return await signUp({
      username: email,
      password,
      options: { userAttributes: { email } }
    });
  };

  const confirm = async (email, code) => {
    return await confirmSignUp({ username: email, confirmationCode: code });
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register, confirm, checkUser }}>
      {children}
    </AuthContext.Provider>
  );
};
