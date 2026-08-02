package com.cbi.banking.service;
 
import com.cbi.banking.dto.CreateAccountRequest;
import com.cbi.banking.entity.Account;
import com.cbi.banking.exception.AccountNotFoundException;
import com.cbi.banking.repository.AccountRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import java.math.BigDecimal;
import java.util.List;
 
@Service  // Spring will manage this class and inject it where needed
@RequiredArgsConstructor  // Lombok: generates constructor for final fields
public class AccountService {
 
    // @RequiredArgsConstructor injects these automatically
    private final AccountRepository accountRepository;
    private final AuditService auditService;
 
    // CREATE ACCOUNT
    public Account createAccount(CreateAccountRequest request) {
        // Generate unique account number: CBI + timestamp last 6 digits
        String accNum = "CBI" + String.valueOf(System.currentTimeMillis()).substring(7);
 
        Account account = new Account();
        account.setAccountNumber(accNum);
        account.setAccountHolderName(request.getAccountHolderName());
        account.setAccountType(Account.AccountType.valueOf(request.getAccountType()));
        account.setBalance(BigDecimal.valueOf(request.getInitialDeposit()));
 
        Account saved = accountRepository.save(account);  // INSERT INTO account ...
 
        // Log this action for audit compliance
        auditService.log("ACCOUNT_CREATED", "ACCOUNT", saved.getAccountNumber(),
            "New " + request.getAccountType() + " account created for "
            + request.getAccountHolderName(), "SUCCESS");
 
        return saved;
    }
 
    // GET ACCOUNT BY NUMBER
    public Account getAccount(String accountNumber) {
        // Optional.orElseThrow: if empty, throws AccountNotFoundException
        Account account = accountRepository.findByAccountNumber(accountNumber)
            .orElseThrow(() -> new AccountNotFoundException(accountNumber));
 
        auditService.log("BALANCE_ENQUIRY", "ACCOUNT", accountNumber,
            "Balance enquiry for " + account.getAccountHolderName(), "SUCCESS");
 
        return account;
    }
 
    // GET ALL ACCOUNTS
    public List<Account> getAllAccounts() {
        return accountRepository.findAll();
    }
 
    // Internal method used by TransactionService
    public Account findAccountOrThrow(String accountNumber) {
        return accountRepository.findByAccountNumber(accountNumber)
            .orElseThrow(() -> new AccountNotFoundException(accountNumber));
    }
}
