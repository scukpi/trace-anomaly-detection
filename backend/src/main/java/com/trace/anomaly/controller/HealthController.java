package com.trace.anomaly.controller;

import com.trace.anomaly.dto.ApiResponse;
import com.trace.anomaly.service.HealthService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/health")
@RequiredArgsConstructor
public class HealthController {

    private final HealthService healthService;

    @GetMapping
    public ApiResponse<Map<String, Object>> health() {
        return ApiResponse.ok(healthService.checkSystemHealth());
    }
}
