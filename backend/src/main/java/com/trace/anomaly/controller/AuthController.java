package com.trace.anomaly.controller;

import com.trace.anomaly.dto.ApiResponse;
import com.trace.anomaly.dto.ChangePasswordRequest;
import com.trace.anomaly.dto.LoginRequest;
import com.trace.anomaly.dto.RegisterRequest;
import com.trace.anomaly.dto.UserProfileDto;
import com.trace.anomaly.service.AuthService;
import com.trace.anomaly.service.OperationLogService;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;
    private final OperationLogService operationLogService;

    @PostMapping("/login")
    public ApiResponse<Map<String, Object>> login(@RequestBody LoginRequest request) {
        Map<String, Object> result = authService.login(request.getUsername(), request.getPassword());
        operationLogService.logWithUser(
                (Long) result.get("userId"),
                (String) result.get("username"),
                "LOGIN",
                "用户登录: " + result.get("username"));
        return ApiResponse.ok(result);
    }

    @PostMapping("/register")
    public ApiResponse<Map<String, Object>> register(@RequestBody RegisterRequest request) {
        Map<String, Object> result = authService.register(request);
        operationLogService.logWithUser(
                (Long) result.get("userId"),
                (String) result.get("username"),
                "REGISTER",
                "新用户注册: " + result.get("username"));
        return ApiResponse.ok(result);
    }

    @PostMapping("/logout")
    public ApiResponse<Void> logout(HttpServletRequest request) {
        String auth = request.getHeader("Authorization");
        if (auth != null && auth.startsWith("Bearer ")) {
            authService.logout(auth.substring(7));
        }
        return ApiResponse.ok(null);
    }

    @GetMapping("/profile")
    public ApiResponse<UserProfileDto> profile() {
        return ApiResponse.ok(authService.getProfile());
    }

    @PutMapping("/password")
    public ApiResponse<Void> changePassword(@RequestBody ChangePasswordRequest request) {
        authService.changePassword(request);
        return ApiResponse.ok(null);
    }

    @GetMapping("/users")
    @PreAuthorize("hasRole('ADMIN')")
    public ApiResponse<List<UserProfileDto>> listUsers() {
        return ApiResponse.ok(authService.listUsers());
    }
}
