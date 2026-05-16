USE lotDog;

/* Uncomment to inspect table contents during testing:
SELECT * FROM users;
SELECT * FROM vehicle;
SELECT * FROM parking_space;
SELECT * FROM traffic_incident;
SELECT * FROM reservation;
SELECT * FROM payment;
SELECT * FROM alert;
SELECT * FROM report;
*/

/* ── TRIGGERS ─────────────────────────────────────────────────────────────── */

DELIMITER $$

/* Fix #6: report now stores NULL for admin_id on non-admin logins rather than
   attributing the report to whatever user happened to log in. Only users with
   the SYSTEM ADMIN role are recorded as the report author. */
CREATE TRIGGER trg_report_after_login
AFTER INSERT ON user_login
FOR EACH ROW
BEGIN
    DECLARE user_role VARCHAR(20);

    SELECT role INTO user_role
    FROM users
    WHERE user_id = NEW.user_id;

    INSERT INTO report (time_stamp, admin_id)
    VALUES (
        CURRENT_TIMESTAMP,
        IF(user_role = 'SYSTEM ADMIN', NEW.user_id, NULL)
    );
END$$

DELIMITER ;

DELIMITER $$

/* Logs a report entry whenever a payment is recorded.
   admin_id is NULL since payments are not admin actions. */
CREATE TRIGGER trg_report_after_payment
AFTER INSERT ON payment
FOR EACH ROW
BEGIN
    INSERT INTO report (time_stamp, admin_id)
    VALUES (CURRENT_TIMESTAMP, NULL);
END$$

DELIMITER ;

DELIMITER $$

/* Fix #7: threshold changed from hardcoded 20 to the actual total space count,
   so the alert fires correctly regardless of how many spaces exist in the lot.
   Fix #8: alert_num and time_stamp omitted, AUTO_INCREMENT and DEFAULT handle them. */
CREATE TRIGGER parking_full_alert
AFTER UPDATE ON parking_space
FOR EACH ROW
BEGIN
    DECLARE occupied_count INT;
    DECLARE total_count INT;

    /* Only run the check when a space transitions TO occupied */
    IF NEW.status = 'OCCUPIED' AND OLD.status <> 'OCCUPIED' THEN
        SELECT COUNT(*) INTO occupied_count
        FROM parking_space
        WHERE status = 'OCCUPIED';

        SELECT COUNT(*) INTO total_count
        FROM parking_space;

        IF occupied_count >= total_count THEN
            INSERT INTO alert (message)
            VALUES ('Parking lot full!');
        END IF;
    END IF;
END$$

DELIMITER ;
