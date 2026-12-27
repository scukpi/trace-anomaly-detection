package com.trace.anomaly.service;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class HealthService {

    private final RestTemplate restTemplate;

    @Value("${ai.service.url}")
    private String aiServiceUrl;

    public Map<String, Object> checkSystemHealth() {
        Map<String, Object> health = new HashMap<>();
        health.put("backend", "ok");

        Map<String, Object> ai = new HashMap<>();
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> resp = restTemplate.getForObject(aiServiceUrl + "/health", Map.class);
            boolean modelLoaded = resp != null && Boolean.TRUE.equals(resp.get("model_loaded"));
            ai.put("status", "ok");
            ai.put("modelLoaded", modelLoaded);
        } catch (Exception e) {
            ai.put("status", "down");
            ai.put("modelLoaded", false);
            ai.put("error", "Python 服务未启动或无法连接");
        }
        health.put("ai", ai);

        boolean allOk = "ok".equals(ai.get("status")) && Boolean.TRUE.equals(ai.get("modelLoaded"));
        health.put("ready", allOk);
        return health;
    }
}
