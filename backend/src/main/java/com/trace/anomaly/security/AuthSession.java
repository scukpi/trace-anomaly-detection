package com.trace.anomaly.security;

import lombok.AllArgsConstructor;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@AllArgsConstructor
public class AuthSession {
    private Long userId;
    private String username;
    private String role;
    private LocalDateTime expireAt;
}
