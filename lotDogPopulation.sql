USE lotDog;

/* Fix #4: all inserts corrected from 'user' to 'users' */
INSERT INTO users (user_id, name, phone_num, role) VALUES
('123456789', 'John S',     '5041110001', 'DRIVER'),
('333445555', 'Franklin W', '5041110002', 'PARKING ASSISTANT'),
('999887777', 'Alicia Z',   '5041110003', 'TRAFFIC OFFICER'),
('987654321', 'Jennifer W', '5041110004', 'SYSTEM ADMIN'),
('666884444', 'Ramesh N',   '5041110005', 'DRIVER'),
('453453453', 'Joyce E',    '5041110006', 'DRIVER'),
('987987987', 'Ahmad J',    '5041110007', 'TRAFFIC OFFICER'),
('888665555', 'James B',    '5041110008', 'SYSTEM ADMIN'),
('111223333', 'Laura R',    '5041110009', 'PARKING ASSISTANT'),
('222334444', 'Carlos V',   '5041110010', 'DRIVER');

INSERT INTO vehicle (vehicle_id, license_plate, vehicle_type, owner_id) VALUES
('V001', 'ABC123', 'SEDAN', '123456789'),
('V002', 'DEF456', 'SUV',   '666884444'),
('V003', 'GHI789', 'TRUCK', '453453453'),
('V004', 'JKL012', 'SEDAN', '987987987'),
('V005', 'MNO345', 'SUV',   '999887777'),
('V006', 'PQR678', 'TRUCK', '888665555'),
('V007', 'STU901', 'SEDAN', '123456789'),
('V008', 'VWX234', 'SUV',   '222334444'),
('V009', 'YZA567', 'TRUCK', '333445555'),
('V010', 'BCD890', 'SEDAN', '987654321');

INSERT INTO parking_space (space_num, status) VALUES
(1,  'VACANT'),   (2,  'OCCUPIED'), (3,  'RESERVED'), (4,  'VACANT'),
(5,  'OCCUPIED'), (6,  'VACANT'),   (7,  'RESERVED'), (8,  'OCCUPIED'),
(9,  'VACANT'),   (10, 'OCCUPIED');

/* Fix #5: reservations restricted to DRIVER role only.
   Removed entries for '999887777' (TRAFFIC OFFICER) and '987654321' (SYSTEM ADMIN);
   replaced with valid DRIVER entries for '222334444' and '123456789'. */
INSERT INTO reservation (reservation_id, driver_id, space_num, start_time, end_time) VALUES
('R001', '123456789', 2,  '08:00:00', '10:00:00'),
('R002', '666884444', 5,  '09:00:00', '11:00:00'),
('R003', '453453453', 3,  '07:30:00', '09:30:00'),
('R004', '222334444', 8,  '12:00:00', '14:00:00'),
('R005', '123456789', 7,  '15:00:00', '17:00:00'),
('R006', '222334444', 1,  '08:30:00', '09:30:00'),
('R007', '666884444', 10, '13:00:00', '15:00:00'),
('R008', '453453453', 4,  '16:00:00', '18:00:00'),
('R009', '666884444', 6,  '10:00:00', '12:00:00'),
('R010', '453453453', 9,  '14:00:00', '16:00:00');

INSERT INTO payment (payment_id, reservation_id, amount, payment_method, payment_time) VALUES
('P001', 'R001', 20, 'CARD',  '08:05:00'),
('P002', 'R002', 25, 'CASH',  '09:10:00'),
('P003', 'R003', 15, 'CHECK', '07:35:00'),
('P004', 'R004', 30, 'CARD',  '12:05:00'),
('P005', 'R005', 18, 'CASH',  '15:05:00'),
('P006', 'R006', 22, 'CARD',  '08:35:00'),
('P007', 'R007', 28, 'CHECK', '13:05:00'),
('P008', 'R008', 20, 'CASH',  '16:05:00'),
('P009', 'R009', 26, 'CARD',  '10:05:00'),
('P010', 'R010', 19, 'CHECK', '14:05:00');

INSERT INTO traffic_incident (incident_id, location, time_stamp, involved_parties) VALUES
('T001', 'Main St & 1st Ave',    '2026-02-09 08:15:00', '123456789'),
('T002', '2nd Ave & Elm St',     '2026-02-09 09:20:00', '666884444'),
('T003', '3rd Ave & Pine St',    '2026-02-09 10:30:00', '453453453'),
('T004', '4th Ave & Oak St',     '2026-02-09 11:45:00', '987987987'),
('T005', '5th Ave & Maple St',   '2026-02-09 12:50:00', '999887777'),
('T006', '6th Ave & Cedar St',   '2026-02-09 13:15:00', '987654321'),
('T007', '7th Ave & Birch St',   '2026-02-09 14:10:00', '333445555'),
('T008', '8th Ave & Spruce St',  '2026-02-09 15:05:00', '888665555'),
('T009', '9th Ave & Walnut St',  '2026-02-09 16:00:00', '123456789'),
('T010', '10th Ave & Cherry St', '2026-02-09 17:00:00', '222334444');

INSERT INTO report (time_stamp, admin_id) VALUES
('2026-02-09 09:00:00', '987654321'),
('2026-02-09 10:00:00', '888665555'),
('2026-02-09 11:00:00', '987654321'),
('2026-02-09 12:00:00', '888665555'),
('2026-02-09 13:00:00', '987654321'),
('2026-02-09 14:00:00', '888665555'),
('2026-02-09 15:00:00', '987654321'),
('2026-02-09 16:00:00', '888665555'),
('2026-02-09 17:00:00', '987654321'),
('2026-02-09 18:00:00', '888665555');

/* alert_num omitted, AUTO_INCREMENT handles it */
INSERT INTO alert (time_stamp, message) VALUES
('2026-02-09 08:00:00', 'Parking lot full'),
('2026-02-09 09:00:00', 'Accident on 2nd Ave'),
('2026-02-09 10:00:00', 'New space available!'),
('2026-02-09 11:00:00', 'Payment system maintenance'),
('2026-02-09 12:00:00', 'New parking rules'),
('2026-02-09 13:00:00', 'Traffic congestion alert! SLOW!'),
('2026-02-09 14:00:00', 'Reminder: cash payments limited to $100'),
('2026-02-09 15:00:00', 'System update completed'),
('2026-02-09 16:00:00', 'Accident cleared'),
('2026-02-09 17:00:00', 'Parking lot monitoring active');
