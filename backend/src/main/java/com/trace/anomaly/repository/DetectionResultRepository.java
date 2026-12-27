package com.trace.anomaly.repository;

import com.trace.anomaly.entity.DetectionResult;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;

public interface DetectionResultRepository extends JpaRepository<DetectionResult, Long> {
    Optional<DetectionResult> findByTraceRecordId(Long traceRecordId);
    List<DetectionResult> findByResultOrderByDetectTimeDesc(String result);

    @Modifying(clearAutomatically = true)
    @Transactional
    void deleteByTraceRecordId(Long traceRecordId);

    @Query("SELECT d FROM DetectionResult d ORDER BY d.detectTime DESC")
    List<DetectionResult> findAllOrderByDetectTimeDesc();
}
