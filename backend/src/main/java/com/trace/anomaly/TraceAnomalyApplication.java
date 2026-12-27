package com.trace.anomaly;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.autoconfigure.security.servlet.UserDetailsServiceAutoConfiguration;

@SpringBootApplication(exclude = UserDetailsServiceAutoConfiguration.class)
public class TraceAnomalyApplication {
    public static void main(String[] args) {
        SpringApplication.run(TraceAnomalyApplication.class, args);
    }
}
