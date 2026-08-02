// ---- AccountNotFoundException.java ----
package com.cbi.banking.exception;
 
public class AccountNotFoundException extends RuntimeException {
    public AccountNotFoundException(String accountNumber) {
        super("Account not found: " + accountNumber);
    }
}
 