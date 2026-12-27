package com.trace.anomaly.dto;

import lombok.Builder;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@Builder
public class UserProfileDto {
    private Long id;
    private String username;
    private String role;
    private LocalDateTime createdAt;
    private long traceCount;
    private long detectionCount;
}
