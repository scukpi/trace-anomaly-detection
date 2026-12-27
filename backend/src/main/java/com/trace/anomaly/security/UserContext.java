package com.trace.anomaly.security;

import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;

/**
 * 业务代码获取当前登录用户。实现基于 Spring Security SecurityContext。
 */
public final class UserContext {

    private UserContext() {
    }

    public static AuthUser currentUser() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth != null && auth.getPrincipal() instanceof AuthUser user) {
            return user;
        }
        return null;
    }

    /** 兼容旧代码：返回会话摘要（expireAt 在 Security 模式下可为 null） */
    public static AuthSession get() {
        AuthUser user = currentUser();
        if (user == null) {
            return null;
        }
        return new AuthSession(user.getUserId(), user.getUsername(), user.getRole(), null);
    }

    public static Long getUserId() {
        AuthUser user = currentUser();
        return user != null ? user.getUserId() : null;
    }

    public static String getRole() {
        AuthUser user = currentUser();
        return user != null ? user.getRole() : null;
    }

    public static String getUsername() {
        AuthUser user = currentUser();
        return user != null ? user.getUsername() : null;
    }
}
