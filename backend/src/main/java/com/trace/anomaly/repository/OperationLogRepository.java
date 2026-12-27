package com.trace.anomaly.repository;

import com.trace.anomaly.entity.OperationLog;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface OperationLogRepository extends JpaRepository<OperationLog, Long> {
    List<OperationLog> findTop50ByUserIdOrderByCreatedAtDesc(Long userId);
    List<OperationLog> findTop100ByOrderByCreatedAtDesc();
}
