// ---- AccountRepository.java ----
package com.cbi.banking.repository;
 
import com.cbi.banking.entity.Account;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;
 
// JpaRepository<Account, Long>:
//   Account = the Entity class this repository manages
//   Long    = the type of the primary key
 
@Repository  // Marks this as a Spring-managed Repository component
public interface AccountRepository extends JpaRepository<Account, Long> {
 
    // Spring Data JPA generates SQL from method name automatically!
    // findBy + AccountNumber → SELECT * FROM account WHERE account_number = ?
    Optional<Account> findByAccountNumber(String accountNumber);
 
    // SELECT * FROM account WHERE account_holder_name LIKE %name%
    List<Account> findByAccountHolderNameContainingIgnoreCase(String name);
 
    // Check if account number already exists
    boolean existsByAccountNumber(String accountNumber);
}
 