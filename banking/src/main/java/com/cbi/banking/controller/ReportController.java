package com.cbi.banking.controller;
 
import com.cbi.banking.dto.ApiResponse;
import com.cbi.banking.entity.AuditLog;
import com.cbi.banking.service.AuditService;
import com.cbi.banking.service.ReportService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.*;
 
@RestController
@RequiredArgsConstructor
public class ReportController {
 
    private final ReportService reportService;
    private final AuditService auditService;
 
    // GET /api/reports/statement/CBI001001
    // Returns: last 10 transactions for this account
    @GetMapping("/api/reports/statement/{accountNumber}")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getMiniStatement(
            @PathVariable String accountNumber) {
        Map<String, Object> statement = reportService.getMiniStatement(accountNumber);
        return ResponseEntity.ok(ApiResponse.success("Mini statement generated", statement));
    }
 
    // GET /api/reports/summary/CBI001001
    // Returns: overall account summary with totals
    @GetMapping("/api/reports/summary/{accountNumber}")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getAccountSummary(
            @PathVariable String accountNumber) {
        Map<String, Object> summary = reportService.getAccountSummary(accountNumber);
        return ResponseEntity.ok(ApiResponse.success("Account summary generated", summary));
    }
 
    // GET /api/audit/logs
    // Returns: all audit log entries (compliance view)
    @GetMapping("/api/audit/logs")
    public ResponseEntity<ApiResponse<List<AuditLog>>> getAllAuditLogs() {
        List<AuditLog> logs = auditService.getAllLogs();
        return ResponseEntity.ok(ApiResponse.success("Audit logs", logs));
    }
}
