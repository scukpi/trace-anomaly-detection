package com.trace.anomaly.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.trace.anomaly.dto.DetectResponseDto;
import com.trace.anomaly.entity.DetectionResult;
import com.trace.anomaly.entity.TraceRecord;
import com.trace.anomaly.repository.DetectionResultRepository;
import com.trace.anomaly.repository.TraceRecordRepository;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.web.client.RestTemplate;

import java.util.*;

@Service
@RequiredArgsConstructor
public class DetectService {

    private final RestTemplate restTemplate;
    private final TraceRecordRepository traceRecordRepository;
    private final DetectionResultRepository detectionResultRepository;
    private final OperationLogService operationLogService;
    private final ObjectMapper objectMapper;
    private final TransactionTemplate transactionTemplate;

    @Value("${ai.service.url}")
    private String aiServiceUrl;

    /**
     * AI 推理不占用数据库事务；仅在落库阶段开启事务。
     */
    public DetectionResult detectAndSave(Long traceRecordId) throws Exception {
        TraceRecord record = assertAccess(traceRecordId);
        DetectResponseDto dto = callDetectApi(record.getRawJson());

        DetectionResult saved = transactionTemplate.execute(status -> {
            try {
                DetectionResult result = buildResult(traceRecordId, dto);
                detectionResultRepository.findByTraceRecordId(traceRecordId)
                        .ifPresent(detectionResultRepository::delete);
                return detectionResultRepository.save(result);
            } catch (RuntimeException e) {
                throw e;
            } catch (Exception e) {
                throw new RuntimeException(e.getMessage(), e);
            }
        });

        operationLogService.log("DETECT",
                String.format("Trace #%d 检测完成: %s (score=%.2f, root=%s)",
                        traceRecordId, dto.getResult(), dto.getTraceScore(),
                        dto.getRootCause() != null ? dto.getRootCause() : "-"));
        return saved;
    }

    public Map<String, Object> getModelInfo() {
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> info = restTemplate.getForObject(aiServiceUrl + "/model", Map.class);
            return info != null ? info : Map.of("loaded", false);
        } catch (Exception e) {
            return Map.of("loaded", false, "error", "AI 服务不可用");
        }
    }

    private TraceRecord assertAccess(Long traceRecordId) {
        TraceRecord record = traceRecordRepository.findById(traceRecordId)
                .orElseThrow(() -> new RuntimeException("Trace not found"));
        if (!"ADMIN".equals(UserContext.getRole()) && !Objects.equals(record.getUserId(), UserContext.getUserId())) {
            throw new RuntimeException("无权访问该 Trace");
        }
        return record;
    }

    private DetectResponseDto callDetectApi(String rawJson) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<String> entity = new HttpEntity<>(rawJson, headers);

        ResponseEntity<DetectResponseDto> response = restTemplate.exchange(
                aiServiceUrl + "/detect?profile=aiops", HttpMethod.POST, entity, DetectResponseDto.class);

        DetectResponseDto dto = response.getBody();
        if (dto == null) throw new RuntimeException("Empty response from AI service");
        return dto;
    }

    private DetectionResult buildResult(Long traceRecordId, DetectResponseDto dto) throws Exception {
        DetectionResult result = new DetectionResult();
        result.setTraceRecordId(traceRecordId);
        result.setResult(dto.getResult());
        result.setTraceScore(dto.getTraceScore());
        result.setRootCause(dto.getRootCause());
        result.setRootCauseScore(dto.getRootCauseScore());
        result.setNodeScoresJson(objectMapper.writeValueAsString(dto.getNodeScores()));
        result.setPropagationPathJson(objectMapper.writeValueAsString(dto.getPropagationPath()));
        result.setGraphJson(objectMapper.writeValueAsString(dto.getGraph()));
        if (dto.getModelProfile() != null && !dto.getModelProfile().isBlank()) {
            result.setModelVersion("GAT-" + dto.getModelProfile());
        } else {
            result.setModelVersion("GAT-AIOps-v1");
        }
        return result;
    }
}
