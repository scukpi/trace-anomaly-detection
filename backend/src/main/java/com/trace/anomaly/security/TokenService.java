package com.trace.anomaly.security;

import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class TokenService {

    private static final int TOKEN_HOURS = 24;
    private final Map<String, AuthSession> sessions = new ConcurrentHashMap<>();

    public String createToken(Long userId, String username, String role) {
        String token = UUID.randomUUID().toString().replace("-", "");
        sessions.put(token, new AuthSession(userId, username, role,
                LocalDateTime.now().plusHours(TOKEN_HOURS)));
        return token;
    }

    public AuthSession validateToken(String token) {
        if (token == null || token.isBlank()) return null;
        AuthSession session = sessions.get(token);
        if (session == null) return null;
        if (session.getExpireAt().isBefore(LocalDateTime.now())) {
            sessions.remove(token);
            return null;
        }
        return session;
    }

    public void removeToken(String token) {
        if (token != null) sessions.remove(token);
    }
}
