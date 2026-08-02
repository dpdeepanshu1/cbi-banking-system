package com.cbi.banking.service;
 
import com.cbi.banking.entity.AuditLog;
import com.cbi.banking.repository.AuditLogRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import java.util.List;
 
@Service
@RequiredArgsConstructor
public class AuditService {
 
    private final AuditLogRepository auditLogRepository;
 
    // Called by every service method to log the action
    public void log(String action, String entityType, String entityId,
                    String details, String status) {
        AuditLog log = new AuditLog();
        log.setAction(action);
        log.setEntityType(entityType);
        log.setEntityId(entityId);
        log.setDetails(details);
        log.setStatus(status);
        log.setPerformedBy("SYSTEM");  // In real system: logged-in user ID
        auditLogRepository.save(log);
    }
 
    public List<AuditLog> getAllLogs() {
        return auditLogRepository.findAllByOrderByTimestampDesc();
    }
 
    public List<AuditLog> getLogsForEntity(String entityId) {
        return auditLogRepository.findByEntityIdOrderByTimestampDesc(entityId);
    }
}
