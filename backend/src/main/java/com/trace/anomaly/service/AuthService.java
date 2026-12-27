package com.trace.anomaly.service;

import com.trace.anomaly.dto.ChangePasswordRequest;
import com.trace.anomaly.dto.RegisterRequest;
import com.trace.anomaly.dto.UserProfileDto;
import com.trace.anomaly.entity.User;
import com.trace.anomaly.repository.DetectionResultRepository;
import com.trace.anomaly.repository.TraceRecordRepository;
import com.trace.anomaly.repository.UserRepository;
import com.trace.anomaly.security.TokenService;
import com.trace.anomaly.security.UserContext;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final TraceRecordRepository traceRecordRepository;
    private final DetectionResultRepository detectionResultRepository;
    private final TokenService tokenService;
    private final PasswordEncoder passwordEncoder;

    public Map<String, Object> login(String username, String password) {
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> new RuntimeException("用户名或密码错误"));

        if (!matchesPassword(password, user.getPassword())) {
            throw new RuntimeException("用户名或密码错误");
        }

        return buildAuthResponse(user);
    }

    public Map<String, Object> register(RegisterRequest request) {
        if (request.getUsername() == null || request.getUsername().length() < 3) {
            throw new RuntimeException("用户名至少 3 个字符");
        }
        if (request.getPassword() == null || request.getPassword().length() < 6) {
            throw new RuntimeException("密码至少 6 个字符");
        }
        if (!request.getPassword().equals(request.getConfirmPassword())) {
            throw new RuntimeException("两次输入的密码不一致");
        }
        if (userRepository.findByUsername(request.getUsername()).isPresent()) {
            throw new RuntimeException("用户名已存在");
        }

        User user = new User();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setRole("USER");
        userRepository.save(user);

        return buildAuthResponse(user);
    }

    public void logout(String token) {
        tokenService.removeToken(token);
    }

    public UserProfileDto getProfile() {
        Long userId = UserContext.getUserId();
        User user = userRepository.findById(userId)
                .orElseThrow(() -> new RuntimeException("用户不存在"));

        long traceCount = traceRecordRepository.countByUserId(userId);
        long detectionCount = traceRecordRepository.findByUserIdOrderByUploadTimeDesc(userId).stream()
                .mapToLong(t -> detectionResultRepository.findByTraceRecordId(t.getId()).isPresent() ? 1 : 0)
                .sum();

        return UserProfileDto.builder()
                .id(user.getId())
                .username(user.getUsername())
                .role(user.getRole())
                .createdAt(user.getCreatedAt())
                .traceCount(traceCount)
                .detectionCount(detectionCount)
                .build();
    }

    public void changePassword(ChangePasswordRequest request) {
        Long userId = UserContext.getUserId();
        User user = userRepository.findById(userId)
                .orElseThrow(() -> new RuntimeException("用户不存在"));

        if (!matchesPassword(request.getOldPassword(), user.getPassword())) {
            throw new RuntimeException("原密码错误");
        }
        if (request.getNewPassword() == null || request.getNewPassword().length() < 6) {
            throw new RuntimeException("新密码至少 6 个字符");
        }
        if (!request.getNewPassword().equals(request.getConfirmPassword())) {
            throw new RuntimeException("两次输入的新密码不一致");
        }

        user.setPassword(passwordEncoder.encode(request.getNewPassword()));
        userRepository.save(user);
    }

    public List<UserProfileDto> listUsers() {
        if (!"ADMIN".equals(UserContext.getRole())) {
            throw new RuntimeException("无权限访问");
        }
        return userRepository.findAll().stream()
                .map(u -> UserProfileDto.builder()
                        .id(u.getId())
                        .username(u.getUsername())
                        .role(u.getRole())
                        .createdAt(u.getCreatedAt())
                        .traceCount(traceRecordRepository.countByUserId(u.getId()))
                        .build())
                .collect(Collectors.toList());
    }

    public void initDefaultUser() {
        userRepository.findByUsername("admin").ifPresentOrElse(user -> {
            // 迁移旧版明文密码
            if (!user.getPassword().startsWith("$2a$") && !user.getPassword().startsWith("$2b$")) {
                user.setPassword(passwordEncoder.encode(user.getPassword()));
                userRepository.save(user);
            }
        }, () -> {
            User admin = new User();
            admin.setUsername("admin");
            admin.setPassword(passwordEncoder.encode("admin123"));
            admin.setRole("ADMIN");
            userRepository.save(admin);
        });
    }

    private Map<String, Object> buildAuthResponse(User user) {
        String token = tokenService.createToken(user.getId(), user.getUsername(), user.getRole());
        Map<String, Object> result = new HashMap<>();
        result.put("userId", user.getId());
        result.put("username", user.getUsername());
        result.put("role", user.getRole());
        result.put("token", token);
        return result;
    }

    private boolean matchesPassword(String raw, String encoded) {
        if (encoded.startsWith("$2a$") || encoded.startsWith("$2b$")) {
            return passwordEncoder.matches(raw, encoded);
        }
        return encoded.equals(raw);
    }
}
