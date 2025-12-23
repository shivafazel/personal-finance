-- Keep a log of any SQL queries you execute as you solve the mystery.
SELECT * FROM crime_scene_reports
WHERE year = 2024 AND month = 7 AND day = 28 AND street = 'Humphrey Street';

SELECT * FROM interviews
WHERE year = 2024 AND month = 7 AND day = 28;

SELECT * FROM phone_calls
WHERE year = 2024 AND month = 7 AND day = 28 AND duration < 60;
SELECT name FROM people WHERE phone_number = '555-1234';

SELECT * FROM atm_transactions
WHERE year = 2024 AND month = 7 AND day = 28;
SELECT name FROM people
JOIN bank_accounts ON people.id = bank_accounts.person_id
JOIN atm_transactions ON bank_accounts.account_number = atm_transactions.account_number
WHERE atm_transactions.year = 2024 AND atm_transactions.month = 7 AND atm_transactions.day  = 28;

SELECT * FROM flights
WHERE year = 2024 AND month = 7 AND day = 29
ORDER BY hour;
SELECT name FROM people
JOIN passengers ON people.id = passengers.passenger_id
WHERE passengers.flight_id = 36;
SELECT destination_airport_id
FROM flights
WHERE id = 36;
SELECT city
FROM airports
WHERE id = 4;


