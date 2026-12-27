package com.trace.anomaly.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.trace.anomaly.entity.DetectionResult;
import com.trace.anomaly.entity.TraceRecord;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 一键导入 AIOps 转换后的 Trace 数据集并批量检测。
 */
@Service
@RequiredArgsConstructor
public class AiopsImportService {

    private final TraceService traceService;
    private final DetectService detectService;
    private final OperationLogService operationLogService;
    private final ObjectMapper objectMapper;

    /** 打乱后的数据集缓存，避免实时监测每批重复读盘。 */
    private final Map<String, List<JsonNode>> poolCache = new ConcurrentHashMap<>();

    @Value("${aiops.dataset.path:}")
    private String datasetPath;

    public Map<String, Object> importAndDetect(int limit, boolean detect, String source) throws Exception {
        return importAndDetect(limit, detect, source, 0);
    }

    /** 从数据集随机起点导入一批（用于一键检测 / 批量检测）。 */
    public Map<String, Object> importRandom(int limit, boolean detect, String source) throws Exception {
        int max = Math.min(Math.max(limit, 1), 50);
        List<JsonNode> pool = loadShuffledPool(source);
        int maxStart = Math.max(0, pool.size() - max);
        int offset = maxStart == 0 ? 0 : new Random().nextInt(maxStart + 1);
        return importAndDetect(max, detect, source, offset);
    }

    /** 仅预览一条 AIOps Trace JSON（不入库），供编辑器填入。 */
    public Map<String, Object> peekSample(String source) throws Exception {
        List<JsonNode> pool = loadShuffledPool(source);
        JsonNode node = pool.get(new Random().nextInt(pool.size()));
        ObjectNode clean = toCleanNode(node);
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("rawJson", objectMapper.readTree(objectMapper.writeValueAsString(clean)));
        data.put("labelIsAnomaly", clean.path("labelIsAnomaly").asBoolean(false));
        data.put("labelRootCause", clean.path("labelRootCause").asText(""));
        return data;
    }

    /**
     * @param offset 在打乱后的数据集中的起始偏移，用于分批实时导入
     */
    public Map<String, Object> importAndDetect(int limit, boolean detect, String source, int offset) throws Exception {
        int max = Math.min(Math.max(limit, 1), 50);
        int start = Math.max(offset, 0);

        List<JsonNode> pool = loadShuffledPool(source);
        int totalPool = pool.size();
        if (start >= totalPool) {
            Map<String, Object> done = new LinkedHashMap<>();
            done.put("source", resolveDatasetPath(source).toAbsolutePath().toString());
            done.put("uploaded", 0);
            done.put("detected", 0);
            done.put("anomaly", 0);
            done.put("offset", start);
            done.put("nextOffset", start);
            done.put("totalPool", totalPool);
            done.put("hasMore", false);
            done.put("results", List.of());
            done.put("finished", true);
            return done;
        }

        int end = Math.min(start + max, totalPool);
        List<JsonNode> candidates = pool.subList(start, end);

        Long userId = UserContext.getUserId();
        List<Map<String, Object>> items = new ArrayList<>();
        int success = 0;
        int anomaly = 0;
        int uploaded = 0;

        for (JsonNode node : candidates) {
            Map<String, Object> item = processOne(node, userId, detect);
            uploaded++;
            if (item.containsKey("result")) {
                success++;
                if ("anomaly".equals(item.get("result"))) {
                    anomaly++;
                }
            }
            items.add(item);
        }

        operationLogService.log("IMPORT_AIOPS",
                String.format("实时导入 AIOps offset=%d 本批 %d 条，检测成功 %d，异常 %d",
                        start, uploaded, success, anomaly));

        Map<String, Object> resp = new LinkedHashMap<>();
        resp.put("source", resolveDatasetPath(source).toAbsolutePath().toString());
        resp.put("uploaded", uploaded);
        resp.put("detected", success);
        resp.put("anomaly", anomaly);
        resp.put("offset", start);
        resp.put("nextOffset", end);
        resp.put("totalPool", totalPool);
        resp.put("hasMore", end < totalPool);
        resp.put("finished", end >= totalPool);
        resp.put("batchIndex", start / Math.max(max, 1) + 1);
        resp.put("results", items);
        return resp;
    }

    private ObjectNode toCleanNode(JsonNode node) {
        ObjectNode clean = objectMapper.createObjectNode();
        clean.put("traceId", node.path("traceId").asText("T-aiops-" + UUID.randomUUID().toString().substring(0, 8)));
        clean.set("spans", node.get("spans"));
        if (node.has("isAnomaly")) {
            clean.put("labelIsAnomaly", node.get("isAnomaly").asBoolean());
        }
        if (node.has("rootCause") && !node.get("rootCause").isNull()) {
            clean.put("labelRootCause", node.get("rootCause").asText());
        }
        return clean;
    }

    private Map<String, Object> processOne(JsonNode node, Long userId, boolean detect) throws Exception {
        ObjectNode clean = toCleanNode(node);
        String rawJson = objectMapper.writeValueAsString(clean);
        TraceRecord record = traceService.saveTrace(rawJson, userId);

        Map<String, Object> item = new LinkedHashMap<>();
        item.put("traceRecordId", record.getId());
        item.put("traceId", record.getTraceId());
        item.put("labelIsAnomaly", clean.path("labelIsAnomaly").asBoolean(false));
        item.put("labelRootCause", clean.path("labelRootCause").asText(""));
        item.put("time", System.currentTimeMillis());

        if (detect) {
            try {
                DetectionResult dr = detectService.detectAndSave(record.getId());
                item.put("result", dr.getResult());
                item.put("traceScore", dr.getTraceScore());
                item.put("rootCause", dr.getRootCause() != null ? dr.getRootCause() : "");
                item.put("modelVersion", dr.getModelVersion());
            } catch (Exception e) {
                item.put("error", e.getMessage());
            }
        }
        return item;
    }

    private List<JsonNode> loadShuffledPool(String source) throws Exception {
        String key = source == null ? "test" : source.toLowerCase();
        List<JsonNode> cached = poolCache.get(key);
        if (cached != null) {
            return cached;
        }
        Path path = resolveDatasetPath(source);
        if (!Files.exists(path)) {
            throw new RuntimeException("AIOps 数据集不存在: " + path.toAbsolutePath()
                    + "。请先运行 ml/aiops_challenge_adapter.py");
        }
        JsonNode root = objectMapper.readTree(path.toFile());
        if (!root.isArray() || root.isEmpty()) {
            throw new RuntimeException("数据集为空或格式错误（需要 Trace JSON 数组）");
        }
        List<JsonNode> candidates = new ArrayList<>();
        root.forEach(candidates::add);
        Collections.shuffle(candidates, new Random(42));
        List<JsonNode> immutable = List.copyOf(candidates);
        poolCache.put(key, immutable);
        return immutable;
    }

    private Path resolveDatasetPath(String source) {
        String file = switch (source == null ? "test" : source.toLowerCase()) {
            case "train" -> "aiops_train.json";
            case "val" -> "aiops_val.json";
            case "all" -> "aiops_all.json";
            default -> "aiops_test.json";
        };

        if (datasetPath != null && !datasetPath.isBlank()) {
            Path configured = Path.of(datasetPath);
            if (Files.isDirectory(configured)) {
                return configured.resolve(file);
            }
            if (Files.isRegularFile(configured)) {
                return configured;
            }
        }

        Path cwd = Path.of("").toAbsolutePath();
        List<Path> candidates = List.of(
                cwd.resolve("data/raw").resolve(file),
                cwd.resolve("../data/raw").resolve(file).normalize(),
                cwd.getParent() != null ? cwd.getParent().resolve("data/raw").resolve(file) : cwd.resolve(file),
                Path.of("d:/Projects/trace-anomaly-detection/data/raw").resolve(file)
        );
        for (Path p : candidates) {
            if (Files.exists(p)) {
                return p;
            }
        }
        return candidates.get(0);
    }
}
