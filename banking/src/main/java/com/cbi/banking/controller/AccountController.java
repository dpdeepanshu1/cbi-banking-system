package com.cbi.banking.controller;
 
import com.cbi.banking.dto.ApiResponse;
import com.cbi.banking.dto.CreateAccountRequest;
import com.cbi.banking.entity.Account;
import com.cbi.banking.service.AccountService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
 
@RestController          // = @Controller + @ResponseBody (returns JSON automatically)
@RequestMapping("/api/accounts")  // All endpoints start with /api/accounts
@RequiredArgsConstructor
public class AccountController {
 
    private final AccountService accountService;
 
    // POST /api/accounts/create
    // Body: { "accountHolderName": "...", "accountType": "SAVINGS", "initialDeposit": 5000 }
    @PostMapping("/create")
    public ResponseEntity<ApiResponse<Account>> createAccount(
            @Valid @RequestBody CreateAccountRequest request) {
        Account account = accountService.createAccount(request);
        return ResponseEntity
            .status(HttpStatus.CREATED)   // HTTP 201 Created
            .body(ApiResponse.success("Account created successfully", account));
    }
 
    // GET /api/accounts/CBI001001
    @GetMapping("/{accountNumber}")
    public ResponseEntity<ApiResponse<Account>> getAccount(
            @PathVariable String accountNumber) {
        Account account = accountService.getAccount(accountNumber);
        return ResponseEntity.ok(
            ApiResponse.success("Account retrieved", account));
    }
 
    // GET /api/accounts/CBI001001/balance
    @GetMapping("/{accountNumber}/balance")
    public ResponseEntity<ApiResponse<Object>> getBalance(
            @PathVariable String accountNumber) {
        Account account = accountService.getAccount(accountNumber);
        var balanceInfo = Map.of(
            "accountNumber", account.getAccountNumber(),
            "accountHolder", account.getAccountHolderName(),
            "balance",       account.getBalance()
        );
        return ResponseEntity.ok(ApiResponse.success("Balance fetched", balanceInfo));
    }
 
    // GET /api/accounts
    @GetMapping
    public ResponseEntity<ApiResponse<List<Account>>> getAllAccounts() {
        return ResponseEntity.ok(
            ApiResponse.success("All accounts", accountService.getAllAccounts()));
    }
}
