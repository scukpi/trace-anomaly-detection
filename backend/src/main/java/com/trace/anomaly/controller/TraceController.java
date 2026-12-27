package com.trace.anomaly.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.trace.anomaly.dto.ApiResponse;
import com.trace.anomaly.entity.DetectionResult;
import com.trace.anomaly.entity.TraceRecord;
import com.trace.anomaly.security.UserContext;
import com.trace.anomaly.service.AiopsImportService;
import com.trace.anomaly.service.DetectService;
import com.trace.anomaly.service.OperationLogService;
import com.trace.anomaly.service.TraceService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/trace")
@RequiredArgsConstructor
public class TraceController {

    private final TraceService traceService;
    private final DetectService detectService;
    private final AiopsImportService aiopsImportService;
    private final OperationLogService operationLogService;
    private final ObjectMapper objectMapper;

    @PostMapping("/upload")
    public ApiResponse<Map<String, Object>> upload(@RequestBody String rawJson) throws Exception {
        Long userId = UserContext.getUserId();
        TraceRecord record = traceService.saveTrace(rawJson, userId);
        operationLogService.log("UPLOAD", "上传 Trace: " + record.getTraceId());
        Map<String, Object> data = new HashMap<>();
        data.put("id", record.getId());
        data.put("traceId", record.getTraceId());
        return ApiResponse.ok(data);
    }

    /** 从 AIOps 数据集随机取 1 条入库（不检测），供编辑器/一键流程使用。 */
    @PostMapping("/generate")
    public ApiResponse<Map<String, Object>> generateFromAiops(
            @RequestParam(defaultValue = "test") String source) throws Exception {
        Map<String, Object> imported = aiopsImportService.importRandom(1, false, source);
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> results = (List<Map<String, Object>>) imported.get("results");
        if (results == null || results.isEmpty()) {
            throw new RuntimeException("AIOps 数据集为空，无法采样");
        }
        Map<String, Object> first = results.get(0);
        Long id = ((Number) first.get("traceRecordId")).longValue();
        TraceRecord record = traceService.getById(id);
        Map<String, Object> data = new HashMap<>();
        data.put("id", record.getId());
        data.put("traceId", record.getTraceId());
        data.put("rawJson", objectMapper.readTree(record.getRawJson()));
        return ApiResponse.ok(data);
    }

    /** 从 AIOps 数据集预览一条（不入库）。 */
    @GetMapping("/sample-aiops")
    public ApiResponse<Map<String, Object>> sampleAiops(
            @RequestParam(defaultValue = "test") String source) throws Exception {
        return ApiResponse.ok(aiopsImportService.peekSample(source));
    }

    /** 随机导入并检测一批 AIOps Trace。 */
    @PostMapping("/batch-detect")
    public ApiResponse<Map<String, Object>> batchDetect(
            @RequestParam(defaultValue = "5") int count,
            @RequestParam(defaultValue = "test") String source) throws Exception {
        Map<String, Object> data = aiopsImportService.importRandom(count, true, source);
        Map<String, Object> resp = new HashMap<>();
        resp.put("total", data.get("uploaded"));
        resp.put("success", data.get("detected"));
        resp.put("anomaly", data.get("anomaly"));
        resp.put("results", data.get("results"));
        return ApiResponse.ok(resp);
    }

    /**
     * 一键导入 AIOps 真实数据集并可选立即检测。
     * @param limit 导入条数
     * @param detect 是否导入后立即检测
     * @param source test|train|val|all
     * @param offset 分批偏移
     */
    @PostMapping("/import-aiops")
    public ApiResponse<Map<String, Object>> importAiops(
            @RequestParam(defaultValue = "30") int limit,
            @RequestParam(defaultValue = "true") boolean detect,
            @RequestParam(defaultValue = "test") String source,
            @RequestParam(defaultValue = "0") int offset) throws Exception {
        return ApiResponse.ok(aiopsImportService.importAndDetect(limit, detect, source, offset));
    }

    @PostMapping("/{id}/detect")
    public ApiResponse<DetectionResult> detect(@PathVariable Long id) throws Exception {
        DetectionResult result = detectService.detectAndSave(id);
        return ApiResponse.ok(result);
    }

    @GetMapping("/{id}")
    public ApiResponse<Map<String, Object>> getTrace(@PathVariable Long id) throws Exception {
        TraceRecord record = traceService.getById(id);
        Map<String, Object> data = new HashMap<>();
        data.put("id", record.getId());
        data.put("traceId", record.getTraceId());
        data.put("rawJson", objectMapper.readTree(record.getRawJson()));
        data.put("uploadTime", record.getUploadTime());
        data.put("userId", record.getUserId());
        return ApiResponse.ok(data);
    }

    @PostMapping("/validate")
    public ApiResponse<Map<String, Object>> validate(@RequestBody String rawJson) throws Exception {
        return ApiResponse.ok(traceService.validateTraceJson(rawJson));
    }

    @PostMapping("/batch-delete")
    public ApiResponse<Map<String, Object>> batchDelete(@RequestBody Map<String, Object> body) {
        @SuppressWarnings("unchecked")
        List<Object> rawIds = (List<Object>) body.get("ids");
        if (rawIds == null || rawIds.isEmpty()) {
            throw new RuntimeException("请选择要删除的 Trace");
        }
        List<Long> ids = rawIds.stream()
                .map(o -> Long.valueOf(o.toString()))
                .toList();
        Map<String, Object> result = traceService.deleteTraces(ids);
        operationLogService.log("BATCH_DELETE",
                String.format("批量删除 Trace %d/%d 条", result.get("deleted"), result.get("requested")));
        return ApiResponse.ok(result);
    }

    @DeleteMapping("/{id}")
    public ApiResponse<Void> delete(@PathVariable Long id) {
        traceService.deleteTrace(id);
        operationLogService.log("DELETE", "删除 Trace #" + id);
        return ApiResponse.ok(null);
    }

    @GetMapping("/list")
    public ApiResponse<List<TraceRecord>> list() {
        if ("ADMIN".equals(UserContext.getRole())) {
            return ApiResponse.ok(traceService.listAll());
        }
        return ApiResponse.ok(traceService.listByUserId(UserContext.getUserId()));
    }
}
