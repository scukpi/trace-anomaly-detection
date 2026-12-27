package com.trace.anomaly.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.trace.anomaly.entity.DetectionResult;
import com.trace.anomaly.entity.TraceRecord;
import com.trace.anomaly.repository.DetectionResultRepository;
import com.trace.anomaly.repository.TraceRecordRepository;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class StatsService {

    private final DetectionResultRepository detectionResultRepository;
    private final TraceRecordRepository traceRecordRepository;
    private final ObjectMapper objectMapper;

    private List<DetectionResult> getScopedResults() {
        if ("ADMIN".equals(UserContext.getRole())) {
            return detectionResultRepository.findAllOrderByDetectTimeDesc();
        }
        Long userId = UserContext.getUserId();
        Set<Long> userTraceIds = traceRecordRepository.findByUserIdOrderByUploadTimeDesc(userId)
                .stream().map(TraceRecord::getId).collect(Collectors.toSet());
        return detectionResultRepository.findAllOrderByDetectTimeDesc().stream()
                .filter(r -> userTraceIds.contains(r.getTraceRecordId()))
                .collect(Collectors.toList());
    }

    public Map<String, Object> getServiceAnomalyStats() throws Exception {
        List<DetectionResult> results = getScopedResults();
        Map<String, int[]> serviceStats = new HashMap<>();

        for (DetectionResult r : results) {
            if (!"anomaly".equals(r.getResult()) || r.getNodeScoresJson() == null) continue;
            Map<String, Double> scores = objectMapper.readValue(
                    r.getNodeScoresJson(), new TypeReference<Map<String, Double>>() {});
            for (Map.Entry<String, Double> e : scores.entrySet()) {
                serviceStats.computeIfAbsent(e.getKey(), k -> new int[2]);
                serviceStats.get(e.getKey())[0]++;
                if (e.getValue() >= 0.5) serviceStats.get(e.getKey())[1]++;
            }
        }

        List<Map<String, Object>> items = new ArrayList<>();
        for (Map.Entry<String, int[]> e : serviceStats.entrySet()) {
            int total = e.getValue()[0];
            int anomaly = e.getValue()[1];
            Map<String, Object> item = new LinkedHashMap<>();
            item.put("service", e.getKey());
            item.put("total", total);
            item.put("anomalyCount", anomaly);
            item.put("anomalyRate", total > 0 ? (double) anomaly / total : 0.0);
            items.add(item);
        }
        items.sort((a, b) -> Double.compare((Double) b.get("anomalyRate"), (Double) a.get("anomalyRate")));

        Map<String, Object> response = new HashMap<>();
        response.put("services", items);
        return response;
    }

    public Map<String, Object> getDailyAnomalyStats() {
        List<DetectionResult> results = getScopedResults();
        Map<LocalDate, int[]> daily = new TreeMap<>();

        for (DetectionResult r : results) {
            LocalDate date = r.getDetectTime().toLocalDate();
            daily.computeIfAbsent(date, d -> new int[2]);
            daily.get(date)[0]++;
            if ("anomaly".equals(r.getResult())) daily.get(date)[1]++;
        }

        List<String> dates = new ArrayList<>();
        List<Integer> totals = new ArrayList<>();
        List<Integer> anomalies = new ArrayList<>();
        for (Map.Entry<LocalDate, int[]> e : daily.entrySet()) {
            dates.add(e.getKey().toString());
            totals.add(e.getValue()[0]);
            anomalies.add(e.getValue()[1]);
        }

        Map<String, Object> response = new HashMap<>();
        response.put("dates", dates);
        response.put("totals", totals);
        response.put("anomalies", anomalies);
        return response;
    }

    public List<DetectionResult> getAnomalyResults() {
        return getScopedResults().stream()
                .filter(r -> "anomaly".equals(r.getResult()))
                .collect(Collectors.toList());
    }

    public List<DetectionResult> searchResults(String result, String keyword) {
        return getScopedResults().stream()
                .filter(r -> result == null || result.isEmpty() || result.equals(r.getResult()))
                .filter(r -> {
                    if (keyword == null || keyword.isEmpty()) return true;
                    String kw = keyword.toLowerCase();
                    return (r.getRootCause() != null && r.getRootCause().toLowerCase().contains(kw))
                            || String.valueOf(r.getTraceRecordId()).contains(kw);
                })
                .collect(Collectors.toList());
    }

    public Map<String, Object> getDashboardSummary() {
        List<DetectionResult> all = getScopedResults();
        long anomalyCount = all.stream().filter(r -> "anomaly".equals(r.getResult())).count();
        long total = all.size();

        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("totalDetections", total);
        summary.put("anomalyCount", anomalyCount);
        summary.put("normalCount", total - anomalyCount);
        summary.put("anomalyRate", total > 0 ? (double) anomalyCount / total : 0.0);

        List<Map<String, Object>> recent = all.stream()
                .filter(r -> "anomaly".equals(r.getResult()))
                .sorted((a, b) -> b.getDetectTime().compareTo(a.getDetectTime()))
                .limit(6)
                .map(r -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", r.getId());
                    m.put("traceRecordId", r.getTraceRecordId());
                    m.put("rootCause", r.getRootCause());
                    m.put("traceScore", r.getTraceScore());
                    m.put("detectTime", r.getDetectTime());
                    return m;
                })
                .collect(Collectors.toList());
        summary.put("recentAnomalies", recent);
        return summary;
    }

    public Map<String, Object> compareResults(Long id1, Long id2) throws Exception {
        assertTraceAccess(id1);
        assertTraceAccess(id2);
        DetectionResult r1 = detectionResultRepository.findByTraceRecordId(id1)
                .orElseThrow(() -> new RuntimeException("检测记录1不存在"));
        DetectionResult r2 = detectionResultRepository.findByTraceRecordId(id2)
                .orElseThrow(() -> new RuntimeException("检测记录2不存在"));

        Map<String, Object> cmp = new LinkedHashMap<>();
        cmp.put("trace1", buildCompareItem(id1, r1));
        cmp.put("trace2", buildCompareItem(id2, r2));
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("bothAnomaly", "anomaly".equals(r1.getResult()) && "anomaly".equals(r2.getResult()));
        summary.put("sameRootCause", Objects.equals(r1.getRootCause(), r2.getRootCause()));
        summary.put("scoreDelta", Math.abs(r1.getTraceScore() - r2.getTraceScore()));
        summary.put("moreAnomalous", r1.getTraceScore() >= r2.getTraceScore() ? id1 : id2);
        cmp.put("nodeScoreDiff", buildNodeScoreDiff(r1, r2));
        cmp.put("summary", summary);
        return cmp;
    }

    private void assertTraceAccess(Long traceRecordId) {
        TraceRecord record = traceRecordRepository.findById(traceRecordId)
                .orElseThrow(() -> new RuntimeException("Trace 不存在"));
        if (!"ADMIN".equals(UserContext.getRole())
                && !Objects.equals(record.getUserId(), UserContext.getUserId())) {
            throw new RuntimeException("无权访问该 Trace");
        }
    }

    private Map<String, Object> buildCompareItem(Long traceId, DetectionResult r) throws Exception {
        Map<String, Object> item = new LinkedHashMap<>();
        item.put("traceRecordId", traceId);
        item.put("result", r.getResult());
        item.put("traceScore", r.getTraceScore());
        item.put("rootCause", r.getRootCause());
        item.put("rootCauseScore", r.getRootCauseScore());
        item.put("detectTime", r.getDetectTime());
        if (r.getNodeScoresJson() != null) {
            item.put("nodeScores", objectMapper.readValue(r.getNodeScoresJson(), Map.class));
        }
        if (r.getGraphJson() != null) {
            item.put("graph", objectMapper.readValue(r.getGraphJson(), Map.class));
        }
        if (r.getPropagationPathJson() != null) {
            item.put("propagationPath", objectMapper.readValue(r.getPropagationPathJson(), List.class));
        }
        return item;
    }

    private List<Map<String, Object>> buildNodeScoreDiff(DetectionResult r1, DetectionResult r2) throws Exception {
        Map<String, Double> s1 = r1.getNodeScoresJson() != null
                ? objectMapper.readValue(r1.getNodeScoresJson(), new TypeReference<Map<String, Double>>() {})
                : Map.of();
        Map<String, Double> s2 = r2.getNodeScoresJson() != null
                ? objectMapper.readValue(r2.getNodeScoresJson(), new TypeReference<Map<String, Double>>() {})
                : Map.of();
        Set<String> services = new TreeSet<>();
        services.addAll(s1.keySet());
        services.addAll(s2.keySet());
        List<Map<String, Object>> diff = new ArrayList<>();
        for (String svc : services) {
            double a = s1.getOrDefault(svc, 0.0);
            double b = s2.getOrDefault(svc, 0.0);
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("service", svc);
            row.put("scoreA", a);
            row.put("scoreB", b);
            row.put("delta", Math.abs(a - b));
            diff.add(row);
        }
        diff.sort((x, y) -> Double.compare((Double) y.get("delta"), (Double) x.get("delta")));
        return diff;
    }
}
