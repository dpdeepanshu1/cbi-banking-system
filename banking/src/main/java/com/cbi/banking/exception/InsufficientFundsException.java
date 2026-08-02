// ---- InsufficientFundsException.java ----
package com.cbi.banking.exception;
 
public class InsufficientFundsException extends RuntimeException {
    public InsufficientFundsException(String accountNumber, double available, double required) {
        super("Insufficient funds in account " + accountNumber +
              ". Available: Rs." + available + ", Required: Rs." + required);
    }
}
 