package com.trace.anomaly.repository;

import com.trace.anomaly.entity.TraceRecord;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface TraceRecordRepository extends JpaRepository<TraceRecord, Long> {
    Optional<TraceRecord> findByTraceId(String traceId);
    List<TraceRecord> findAllByOrderByUploadTimeDesc();
    List<TraceRecord> findByUserIdOrderByUploadTimeDesc(Long userId);
    long countByUserId(Long userId);
}
