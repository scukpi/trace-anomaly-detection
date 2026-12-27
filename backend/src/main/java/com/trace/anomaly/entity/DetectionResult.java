package com.trace.anomaly.entity;

import jakarta.persistence.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@Entity
@Table(name = "detection_result")
public class DetectionResult {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "trace_record_id", nullable = false)
    private Long traceRecordId;

    @Column(nullable = false, length = 20)
    private String result;

    @Column(name = "trace_score", nullable = false)
    private Double traceScore;

    @Column(name = "root_cause", length = 100)
    private String rootCause;

    @Column(name = "root_cause_score")
    private Double rootCauseScore;

    @Column(name = "node_scores_json", columnDefinition = "TEXT")
    private String nodeScoresJson;

    @Column(name = "propagation_path_json", columnDefinition = "TEXT")
    private String propagationPathJson;

    @Column(name = "graph_json", columnDefinition = "TEXT")
    private String graphJson;

    @Column(name = "model_version", length = 50)
    private String modelVersion = "GAT-AIOps-v1";

    @Column(name = "detect_time")
    private LocalDateTime detectTime = LocalDateTime.now();
}
