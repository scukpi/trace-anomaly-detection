package com.trace.anomaly.dto;

import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
public class DetectResponseDto {
    private String traceId;
    private String result;
    private Double traceScore;
    private String rootCause;
    private Double rootCauseScore;
    private Map<String, Double> nodeScores;
    private List<String> propagationPath;
    private Map<String, Object> graph;
    private String modelProfile;
}
