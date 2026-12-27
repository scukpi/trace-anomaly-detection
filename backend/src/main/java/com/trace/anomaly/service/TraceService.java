package com.trace.anomaly.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.trace.anomaly.entity.TraceRecord;
import com.trace.anomaly.repository.DetectionResultRepository;
import com.trace.anomaly.repository.TraceRecordRepository;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
@RequiredArgsConstructor
public class TraceService {

    private final TraceRecordRepository traceRecordRepository;
    private final DetectionResultRepository detectionResultRepository;
    private final ObjectMapper objectMapper;

    public TraceRecord saveTrace(String rawJson, Long userId) throws Exception {
        JsonNode node = objectMapper.readTree(rawJson);
        String traceId = node.has("traceId") ? node.get("traceId").asText() : UUID.randomUUID().toString();

        TraceRecord record = new TraceRecord();
        record.setTraceId(traceId);
        record.setRawJson(rawJson);
        record.setUserId(userId);
        return traceRecordRepository.save(record);
    }

    public TraceRecord getById(Long id) {
        TraceRecord record = traceRecordRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Trace not found"));
        assertAccess(record);
        return record;
    }

    private void assertAccess(TraceRecord record) {
        if (!"ADMIN".equals(UserContext.getRole())
                && !Objects.equals(record.getUserId(), UserContext.getUserId())) {
            throw new RuntimeException("无权访问该 Trace");
        }
    }

    public List<TraceRecord> listAll() {
        return traceRecordRepository.findAllByOrderByUploadTimeDesc();
    }

    public List<TraceRecord> listByUserId(Long userId) {
        return traceRecordRepository.findByUserIdOrderByUploadTimeDesc(userId);
    }

    @Transactional
    public void deleteTrace(Long id) {
        TraceRecord record = getById(id);
        detectionResultRepository.deleteByTraceRecordId(id);
        traceRecordRepository.delete(record);
    }

    @Transactional
    public Map<String, Object> deleteTraces(List<Long> ids) {
        if (ids == null || ids.isEmpty()) {
            throw new RuntimeException("请选择要删除的 Trace");
        }
        int deleted = 0;
        List<Long> failed = new ArrayList<>();
        for (Long id : ids) {
            if (id == null) continue;
            try {
                deleteTrace(id);
                deleted++;
            } catch (Exception e) {
                failed.add(id);
            }
        }
        Map<String, Object> resp = new LinkedHashMap<>();
        resp.put("requested", ids.size());
        resp.put("deleted", deleted);
        resp.put("failed", failed);
        return resp;
    }

    public Map<String, Object> validateTraceJson(String rawJson) throws Exception {
        Map<String, Object> result = new LinkedHashMap<>();
        List<String> errors = new ArrayList<>();
        List<String> warnings = new ArrayList<>();

        JsonNode node;
        try {
            node = objectMapper.readTree(rawJson);
        } catch (Exception e) {
            errors.add("JSON 格式无效: " + e.getMessage());
            result.put("valid", false);
            result.put("errors", errors);
            result.put("warnings", warnings);
            return result;
        }

        if (!node.has("spans") || !node.get("spans").isArray()) {
            errors.add("缺少 spans 数组");
        } else {
            JsonNode spans = node.get("spans");
            if (spans.size() < 2) {
                errors.add("spans 至少需要 2 个节点");
            }
            Set<String> spanIds = new HashSet<>();
            for (int i = 0; i < spans.size(); i++) {
                JsonNode span = spans.get(i);
                if (!span.has("spanId")) errors.add("Span[" + i + "] 缺少 spanId");
                if (!span.has("service")) errors.add("Span[" + i + "] 缺少 service");
                else if (spanIds.contains(span.get("service").asText())) {
                    warnings.add("服务 " + span.get("service").asText() + " 出现多次，将自动聚合");
                }
                spanIds.add(span.has("spanId") ? span.get("spanId").asText() : "");
                if (!span.has("duration")) warnings.add("Span[" + i + "] 缺少 duration，将默认为 0");
            }
        }

        result.put("valid", errors.isEmpty());
        result.put("errors", errors);
        result.put("warnings", warnings);
        result.put("traceId", node.has("traceId") ? node.get("traceId").asText() : null);
        result.put("spanCount", node.has("spans") ? node.get("spans").size() : 0);
        return result;
    }

}
