package com.cbi.banking.service;
 
import com.cbi.banking.entity.Account;
import com.cbi.banking.entity.Transaction;
import com.cbi.banking.repository.TransactionRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import java.math.BigDecimal;
import java.util.*;
 
@Service
@RequiredArgsConstructor
public class ReportService {
 
    private final TransactionRepository transactionRepository;
    private final AccountService accountService;
 
    // MINI STATEMENT: Last 10 transactions
    public Map<String, Object> getMiniStatement(String accountNumber) {
        Account account = accountService.getAccount(accountNumber);
 
        // Fetch last 10 transactions where this account is sender OR receiver
        List<Transaction> transactions =
            transactionRepository
              .findTop10ByFromAccountNumberOrToAccountNumberOrderByTimestampDesc(
                  accountNumber, accountNumber);
 
        Map<String, Object> report = new LinkedHashMap<>();
        report.put("accountNumber",    account.getAccountNumber());
        report.put("accountHolder",    account.getAccountHolderName());
        report.put("currentBalance",   account.getBalance());
        report.put("totalTransactions", transactions.size());
        report.put("transactions",     transactions);
        report.put("generatedAt",      java.time.LocalDateTime.now());
 
        return report;
    }
 
    // ACCOUNT SUMMARY: Overall financial picture
    public Map<String, Object> getAccountSummary(String accountNumber) {
        Account account = accountService.getAccount(accountNumber);
 
        List<Transaction> allTxns =
            transactionRepository.findByFromAccountNumberOrToAccountNumber(
                accountNumber, accountNumber);
 
        // Calculate totals
        BigDecimal totalDebits = allTxns.stream()
            .filter(t -> t.getFromAccountNumber().equals(accountNumber)
                      && t.getType() != Transaction.TransactionType.DEPOSIT)
            .map(Transaction::getAmount)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
 
        BigDecimal totalCredits = allTxns.stream()
            .filter(t -> (t.getToAccountNumber() != null
                         && t.getToAccountNumber().equals(accountNumber))
                      || t.getType() == Transaction.TransactionType.DEPOSIT)
            .map(Transaction::getAmount)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
 
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("accountNumber",    account.getAccountNumber());
        summary.put("accountHolder",    account.getAccountHolderName());
        summary.put("accountType",      account.getAccountType());
        summary.put("status",           account.getStatus());
        summary.put("currentBalance",   account.getBalance());
        summary.put("totalTransactions", allTxns.size());
        summary.put("totalDebits",      totalDebits);
        summary.put("totalCredits",     totalCredits);
        summary.put("generatedAt",      java.time.LocalDateTime.now());
 
        return summary;
    }
}
