INSERT INTO account
(account_number, account_holder_name, account_type, balance, status, created_at)
SELECT
'CBI001001',
'Deepanshu Yadav',
'SAVINGS',
50000.00,
'ACTIVE',
CURRENT_TIMESTAMP
WHERE NOT EXISTS
(
SELECT 1
FROM account
WHERE account_number='CBI001001'
);

INSERT INTO account
(account_number, account_holder_name, account_type, balance, status, created_at)
SELECT
'CBI001002',
'Ramesh Kumar',
'SAVINGS',
25000.00,
'ACTIVE',
CURRENT_TIMESTAMP
WHERE NOT EXISTS
(
SELECT 1
FROM account
WHERE account_number='CBI001002'
);

INSERT INTO account
(account_number, account_holder_name, account_type, balance, status, created_at)
SELECT
'CBI001003',
'Priya Sharma',
'CURRENT',
100000.00,
'ACTIVE',
CURRENT_TIMESTAMP
WHERE NOT EXISTS
(
SELECT 1
FROM account
WHERE account_number='CBI001003'
);