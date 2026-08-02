package com.cbi.banking;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

// @SpringBootApplication = @Configuration + @EnableAutoConfiguration + @ComponentScan
// It tells Spring: "scan all classes in this package, auto-configure everything"
@SpringBootApplication(scanBasePackages = {"com.cbi.banking", "com.cbi.banking_api"})
public class BankingApiApplication {

    public static void main(String[] args) {
        // This starts the embedded Tomcat server on port 8080
        SpringApplication.run(BankingApiApplication.class, args);
        System.out.println("===========================================");
        System.out.println("  CBI Banking API is running!");
        System.out.println("  URL: http://localhost:8080");
        System.out.println("  H2 Console: http://localhost:8080/h2-console");
        System.out.println("===========================================");
    }
}
