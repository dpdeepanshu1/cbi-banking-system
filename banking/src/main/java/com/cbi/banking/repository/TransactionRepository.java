// ---- TransactionRepository.java ----
package com.cbi.banking.repository;
 
import com.cbi.banking.entity.Transaction;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;
 
@Repository
public interface TransactionRepository extends JpaRepository<Transaction, Long> {
 
    // Get all transactions for an account (as sender or receiver)
    // ORDER BY timestamp DESC = latest first (for mini statement)
    List<Transaction> findByFromAccountNumberOrToAccountNumber(
        String fromAccount, String toAccount);
 
    // Get last N transactions (for mini statement)
    // Spring generates: SELECT * FROM transaction WHERE ... ORDER BY timestamp DESC LIMIT ?
    List<Transaction> findTop10ByFromAccountNumberOrToAccountNumberOrderByTimestampDesc(
        String fromAccount, String toAccount);
 
    Optional<Transaction> findByTransactionId(String transactionId);
}