package com.cbi.banking.service;
 
import com.cbi.banking.dto.DepositWithdrawRequest;
import com.cbi.banking.dto.TransferRequest;
import com.cbi.banking.entity.Account;
import com.cbi.banking.entity.Transaction;
import com.cbi.banking.exception.InsufficientFundsException;
import com.cbi.banking.repository.AccountRepository;
import com.cbi.banking.repository.TransactionRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.math.BigDecimal;
 
@Service
@RequiredArgsConstructor
public class TransactionService {
 
    private final AccountRepository accountRepository;
    private final TransactionRepository transactionRepository;
    private final AccountService accountService;
    private final AuditService auditService;
 
    // ═══════════════════════════════════════════════════════════
    // DEPOSIT MONEY
    // ═══════════════════════════════════════════════════════════
    @Transactional  // If anything fails, DB is rolled back automatically
    public Transaction deposit(DepositWithdrawRequest request) {
        BigDecimal amount = BigDecimal.valueOf(request.getAmount());
 
        // Find the account
        Account account = accountService.findAccountOrThrow(request.getAccountNumber());
 
        // Add money to account balance
        account.setBalance(account.getBalance().add(amount));
        accountRepository.save(account);   // UPDATE account SET balance = ? WHERE ...
 
        // Create transaction record
        Transaction txn = new Transaction();
        txn.setFromAccountNumber(request.getAccountNumber());
        txn.setType(Transaction.TransactionType.DEPOSIT);
        txn.setAmount(amount);
        txn.setBalanceAfterTransaction(account.getBalance());
        txn.setRemarks(request.getRemarks() != null ? request.getRemarks() : "Cash Deposit");
        txn.setStatus(Transaction.TransactionStatus.SUCCESS);
 
        Transaction saved = transactionRepository.save(txn);
 
        auditService.log("DEPOSIT", "TRANSACTION", saved.getTransactionId(),
            "Deposited Rs." + amount + " to " + request.getAccountNumber(), "SUCCESS");
 
        return saved;
    }
 
    // ═══════════════════════════════════════════════════════════
    // WITHDRAW MONEY
    // ═══════════════════════════════════════════════════════════
    @Transactional
    public Transaction withdraw(DepositWithdrawRequest request) {
        BigDecimal amount = BigDecimal.valueOf(request.getAmount());
 
        Account account = accountService.findAccountOrThrow(request.getAccountNumber());
 
        // CRITICAL CHECK: Is balance sufficient?
        if (account.getBalance().compareTo(amount) < 0) {
            throw new InsufficientFundsException(
                request.getAccountNumber(),
                account.getBalance().doubleValue(),
                request.getAmount()
            );
        }
 
        // Deduct money from balance
        account.setBalance(account.getBalance().subtract(amount));
        accountRepository.save(account);
 
        Transaction txn = new Transaction();
        txn.setFromAccountNumber(request.getAccountNumber());
        txn.setType(Transaction.TransactionType.WITHDRAWAL);
        txn.setAmount(amount);
        txn.setBalanceAfterTransaction(account.getBalance());
        txn.setRemarks(request.getRemarks() != null ? request.getRemarks() : "Cash Withdrawal");
        txn.setStatus(Transaction.TransactionStatus.SUCCESS);
 
        return transactionRepository.save(txn);
    }
 
    // ═══════════════════════════════════════════════════════════
    // FUND TRANSFER (Like NEFT/IMPS between two accounts)
    // ═══════════════════════════════════════════════════════════
    @Transactional  // CRITICAL: Both debit AND credit must succeed together
    public Transaction transfer(TransferRequest request) {
        BigDecimal amount = BigDecimal.valueOf(request.getAmount());
 
        // Validation: Cannot transfer to the same account
        if (request.getFromAccountNumber().equals(request.getToAccountNumber())) {
            throw new IllegalArgumentException("Cannot transfer to the same account");
        }
 
        // Get both accounts
        Account fromAccount = accountService.findAccountOrThrow(request.getFromAccountNumber());
        Account toAccount   = accountService.findAccountOrThrow(request.getToAccountNumber());
 
        // Check sender has enough balance
        if (fromAccount.getBalance().compareTo(amount) < 0) {
            throw new InsufficientFundsException(
                request.getFromAccountNumber(),
                fromAccount.getBalance().doubleValue(),
                request.getAmount()
            );
        }
 
        // DEBIT sender account
        fromAccount.setBalance(fromAccount.getBalance().subtract(amount));
        accountRepository.save(fromAccount);
 
        // CREDIT receiver account
        toAccount.setBalance(toAccount.getBalance().add(amount));
        accountRepository.save(toAccount);
        // If the save above fails → @Transactional rolls back the debit too!
 
        // Record the transaction
        Transaction txn = new Transaction();
        txn.setFromAccountNumber(request.getFromAccountNumber());
        txn.setToAccountNumber(request.getToAccountNumber());
        txn.setType(Transaction.TransactionType.TRANSFER);
        txn.setAmount(amount);
        txn.setBalanceAfterTransaction(fromAccount.getBalance());
        txn.setRemarks(request.getRemarks() != null ? request.getRemarks()
            : "Fund transfer to " + toAccount.getAccountHolderName());
        txn.setStatus(Transaction.TransactionStatus.SUCCESS);
 
        Transaction saved = transactionRepository.save(txn);
 
        auditService.log("FUND_TRANSFER", "TRANSACTION", saved.getTransactionId(),
            "Rs." + amount + " transferred from " + request.getFromAccountNumber()
            + " to " + request.getToAccountNumber(), "SUCCESS");
 
        return saved;
    }
}
