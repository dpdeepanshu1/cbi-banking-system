-- ============================================================
-- CBI Banking System - Initial Test Data
-- This runs automatically when the app starts
-- ============================================================
 
-- Create 3 sample accounts
INSERT INTO account (id, account_number, account_holder_name, account_type,
                     balance, status, created_at)
VALUES (1, 'CBI001001', 'Deepanshu Yadav',    'SAVINGS',  50000.00, 'ACTIVE', NOW());
 
INSERT INTO account (id, account_number, account_holder_name, account_type,
                     balance, status, created_at)
VALUES (2, 'CBI001002', 'Ramesh Kumar',       'SAVINGS',  25000.00, 'ACTIVE', NOW());
 
INSERT INTO account (id, account_number, account_holder_name, account_type,
                     balance, status, created_at)
VALUES (3, 'CBI001003', 'Priya Sharma',       'CURRENT',  100000.00, 'ACTIVE', NOW());
