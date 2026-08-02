// ---- CreateAccountRequest.java ----
package com.cbi.banking.dto;

import jakarta.validation.constraints.*;

public class CreateAccountRequest {

    @NotBlank(message = "Account holder name is required")
    @Size(min = 2, max = 100)
    private String accountHolderName;

    @NotNull(message = "Account type is required")
    private String accountType;

    @DecimalMin(value = "0.0", message = "Initial deposit cannot be negative")
    private double initialDeposit;

    public String getAccountHolderName() { return accountHolderName; }
    public void setAccountHolderName(String accountHolderName) { this.accountHolderName = accountHolderName; }
    public String getAccountType() { return accountType; }
    public void setAccountType(String accountType) { this.accountType = accountType; }
    public double getInitialDeposit() { return initialDeposit; }
    public void setInitialDeposit(double initialDeposit) { this.initialDeposit = initialDeposit; }
}
 