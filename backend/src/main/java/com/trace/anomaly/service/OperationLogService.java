package com.trace.anomaly.service;

import com.trace.anomaly.entity.OperationLog;
import com.trace.anomaly.repository.OperationLogRepository;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
@RequiredArgsConstructor
public class OperationLogService {

    private final OperationLogRepository logRepository;

    public void log(String action, String detail) {
        logWithUser(UserContext.getUserId(),
                UserContext.getUsername() != null ? UserContext.getUsername() : "system",
                action, detail);
    }

    public void logWithUser(Long userId, String username, String action, String detail) {
        OperationLog log = new OperationLog();
        log.setUserId(userId);
        log.setUsername(username != null ? username : "system");
        log.setAction(action);
        log.setDetail(detail);
        logRepository.save(log);
    }

    public List<OperationLog> recentForCurrentUser() {
        Long userId = UserContext.getUserId();
        if ("ADMIN".equals(UserContext.getRole())) {
            return logRepository.findTop100ByOrderByCreatedAtDesc();
        }
        return logRepository.findTop50ByUserIdOrderByCreatedAtDesc(userId);
    }
}
