CREATE DATABASE IF NOT EXISTS lotDog;
USE lotDog;

/* Disable FK checks so tables can be dropped in any order */
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS user_login;
DROP TABLE IF EXISTS payment;
DROP TABLE IF EXISTS reservation;
DROP TABLE IF EXISTS vehicle;
DROP TABLE IF EXISTS traffic_incident;
DROP TABLE IF EXISTS report;
DROP TABLE IF EXISTS alert;
DROP TABLE IF EXISTS parking_space;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

/* ── TABLES ───────────────────────────────────────────────────────────────── */

/* Fix #1/#2: table renamed to 'users' consistently; all FK references updated */
CREATE TABLE users (
    user_id   VARCHAR(9)  NOT NULL,
    name      VARCHAR(15) NOT NULL,
    phone_num VARCHAR(10),
    /* ENUM restricts role to known values; extend here if new roles are added */
    role ENUM('DRIVER', 'PARKING ASSISTANT', 'TRAFFIC OFFICER', 'SYSTEM ADMIN') NOT NULL,
    CONSTRAINT user_pk PRIMARY KEY (user_id)
);

CREATE TABLE vehicle (
    vehicle_id    VARCHAR(9) NOT NULL,
    license_plate VARCHAR(6) NOT NULL, /* Louisiana plate standard: 6 characters */
    vehicle_type  ENUM('SEDAN', 'TRUCK', 'SUV') NOT NULL,
    owner_id      VARCHAR(9) NULL,
    CONSTRAINT vehicle_pk PRIMARY KEY (vehicle_id)
);

CREATE TABLE parking_space (
    space_num INTEGER NOT NULL,
    status    ENUM('VACANT', 'OCCUPIED', 'RESERVED') NOT NULL,
    CONSTRAINT parking_space_pk PRIMARY KEY (space_num)
);

CREATE TABLE reservation (
    reservation_id VARCHAR(9) NOT NULL,
    driver_id      VARCHAR(9) NOT NULL,
    space_num      INTEGER    NOT NULL,
    start_time     TIME       NOT NULL,
    end_time       TIME       NOT NULL,
    CONSTRAINT reservation_pk PRIMARY KEY (reservation_id)
);

CREATE TABLE payment (
    payment_id     VARCHAR(9) NOT NULL,
    reservation_id VARCHAR(9) NOT NULL,
    amount         INTEGER    NOT NULL,
    payment_method ENUM('CARD', 'CASH', 'CHECK') NOT NULL,
    payment_time   TIME NOT NULL,
    CONSTRAINT payment_pk PRIMARY KEY (payment_id)
);

CREATE TABLE traffic_incident (
    incident_id      VARCHAR(9)  NOT NULL,
    location         VARCHAR(50),
    time_stamp       TIMESTAMP   NOT NULL,
    involved_parties VARCHAR(9)  NULL,
    CONSTRAINT incident_pk PRIMARY KEY (incident_id)
);

CREATE TABLE report (
    report_num INTEGER   NOT NULL AUTO_INCREMENT, /* AUTO_INCREMENT avoids manual PK management in triggers */
    time_stamp TIMESTAMP NULL,
    admin_id   VARCHAR(9) NULL,
    CONSTRAINT report_pk PRIMARY KEY (report_num)
);

/* Fix #8: alert_num is AUTO_INCREMENT so triggers can insert without supplying a PK value */
CREATE TABLE alert (
    alert_num  INTEGER      NOT NULL AUTO_INCREMENT,
    time_stamp TIMESTAMP    NULL,
    message    VARCHAR(50)  NOT NULL,
    CONSTRAINT alert_pk PRIMARY KEY (alert_num)
);

CREATE TABLE user_login (
    login_id   INT       AUTO_INCREMENT PRIMARY KEY,
    user_id    VARCHAR(9) NOT NULL,
    login_time TIMESTAMP  DEFAULT CURRENT_TIMESTAMP,
    /* Fix #2: corrected FK reference from 'user' to 'users' */
    FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

/* ── FOREIGN KEYS ─────────────────────────────────────────────────────────── */

/* Fix #2: all FK references updated from 'user' to 'users' */

ALTER TABLE vehicle
ADD CONSTRAINT vehicle_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users(user_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE;

ALTER TABLE reservation
ADD CONSTRAINT reservation_space_fk
    FOREIGN KEY (space_num) REFERENCES parking_space(space_num)
        ON DELETE CASCADE
        ON UPDATE CASCADE;

ALTER TABLE reservation
ADD CONSTRAINT reservation_driver_fk
    FOREIGN KEY (driver_id) REFERENCES users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE;

ALTER TABLE payment
ADD CONSTRAINT payment_reservation_fk
    FOREIGN KEY (reservation_id) REFERENCES reservation(reservation_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE;

ALTER TABLE traffic_incident
ADD CONSTRAINT incident_user_fk
    FOREIGN KEY (involved_parties) REFERENCES users(user_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE;

ALTER TABLE report
ADD CONSTRAINT report_admin_fk
    FOREIGN KEY (admin_id) REFERENCES users(user_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE;
