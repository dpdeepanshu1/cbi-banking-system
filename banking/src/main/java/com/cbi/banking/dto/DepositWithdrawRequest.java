// ---- DepositWithdrawRequest.java ----
package com.cbi.banking.dto;

import jakarta.validation.constraints.*;

public class DepositWithdrawRequest {
    @NotBlank
    private String accountNumber;

    @NotNull
    @DecimalMin(value = "1.0", message = "Amount must be at least 1 rupee")
    private Double amount;

    private String remarks;

    public String getAccountNumber() { return accountNumber; }
    public void setAccountNumber(String accountNumber) { this.accountNumber = accountNumber; }
    public Double getAmount() { return amount; }
    public void setAmount(Double amount) { this.amount = amount; }
    public String getRemarks() { return remarks; }
    public void setRemarks(String remarks) { this.remarks = remarks; }
}
 