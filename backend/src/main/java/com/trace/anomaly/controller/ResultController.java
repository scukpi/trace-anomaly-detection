package com.trace.anomaly.controller;

import com.trace.anomaly.dto.ApiResponse;
import com.trace.anomaly.entity.DetectionResult;
import com.trace.anomaly.repository.DetectionResultRepository;
import com.trace.anomaly.service.DetectService;
import com.trace.anomaly.service.OperationLogService;
import com.trace.anomaly.service.StatsService;
import com.trace.anomaly.service.TraceService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class ResultController {

    private final DetectionResultRepository detectionResultRepository;
    private final StatsService statsService;
    private final DetectService detectService;
    private final OperationLogService operationLogService;
    private final TraceService traceService;

    @GetMapping("/results")
    public ApiResponse<List<DetectionResult>> listResults(
            @RequestParam(required = false) String result,
            @RequestParam(required = false) String keyword) {
        if (result != null && !result.isEmpty() || keyword != null && !keyword.isEmpty()) {
            return ApiResponse.ok(statsService.searchResults(result, keyword));
        }
        return ApiResponse.ok(statsService.searchResults(null, null));
    }

    @GetMapping("/results/{traceRecordId}")
    public ApiResponse<DetectionResult> getByTrace(@PathVariable Long traceRecordId) {
        traceService.getById(traceRecordId);
        return detectionResultRepository.findByTraceRecordId(traceRecordId)
                .map(ApiResponse::ok)
                .orElse(ApiResponse.error("Result not found"));
    }

    @GetMapping("/compare")
    public ApiResponse<Map<String, Object>> compare(
            @RequestParam Long id1,
            @RequestParam Long id2) throws Exception {
        return ApiResponse.ok(statsService.compareResults(id1, id2));
    }

    @GetMapping("/model/info")
    public ApiResponse<Map<String, Object>> modelInfo() {
        return ApiResponse.ok(detectService.getModelInfo());
    }

    @GetMapping("/logs")
    public ApiResponse<?> logs() {
        return ApiResponse.ok(operationLogService.recentForCurrentUser());
    }

    @GetMapping("/dashboard/summary")
    public ApiResponse<Map<String, Object>> dashboardSummary() {
        return ApiResponse.ok(statsService.getDashboardSummary());
    }

    @GetMapping("/stats/service-anomaly")
    public ApiResponse<Map<String, Object>> serviceAnomaly() throws Exception {
        return ApiResponse.ok(statsService.getServiceAnomalyStats());
    }

    @GetMapping("/stats/daily")
    public ApiResponse<Map<String, Object>> dailyStats() {
        return ApiResponse.ok(statsService.getDailyAnomalyStats());
    }
}
