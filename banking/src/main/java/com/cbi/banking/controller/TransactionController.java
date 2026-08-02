package com.cbi.banking.controller;
 
import com.cbi.banking.dto.*;
import com.cbi.banking.entity.Transaction;
import com.cbi.banking.service.TransactionService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
 
@RestController
@RequestMapping("/api/transactions")
@RequiredArgsConstructor
public class TransactionController {
 
    private final TransactionService transactionService;
 
    // POST /api/transactions/deposit
    // Body: { "accountNumber": "CBI001001", "amount": 5000, "remarks": "Salary" }
    @PostMapping("/deposit")
    public ResponseEntity<ApiResponse<Transaction>> deposit(
            @Valid @RequestBody DepositWithdrawRequest request) {
        Transaction txn = transactionService.deposit(request);
        return ResponseEntity.ok(ApiResponse.success("Deposit successful", txn));
    }
 
    // POST /api/transactions/withdraw
    // Body: { "accountNumber": "CBI001001", "amount": 2000, "remarks": "ATM" }
    @PostMapping("/withdraw")
    public ResponseEntity<ApiResponse<Transaction>> withdraw(
            @Valid @RequestBody DepositWithdrawRequest request) {
        Transaction txn = transactionService.withdraw(request);
        return ResponseEntity.ok(ApiResponse.success("Withdrawal successful", txn));
    }
 
    // POST /api/transactions/transfer
    // Body: { "fromAccountNumber": "CBI001001", "toAccountNumber": "CBI001002",
    //         "amount": 10000, "remarks": "Rent payment" }
    @PostMapping("/transfer")
    public ResponseEntity<ApiResponse<Transaction>> transfer(
            @Valid @RequestBody TransferRequest request) {
        Transaction txn = transactionService.transfer(request);
        return ResponseEntity.ok(ApiResponse.success("Transfer successful", txn));
    }
}
